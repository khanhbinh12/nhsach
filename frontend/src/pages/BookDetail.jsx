import { useEffect, useState } from "react";
import { Link, useLocation, useNavigate, useParams } from "react-router-dom";
import { api, ngay, tien } from "../api";
import { BieuTuongGio, LuoiSach, phanTramGiam } from "../components/BookCard";
import Cover from "../components/Cover";
import { TrangThaiTai } from "../components/Layout";
import { Truong } from "../components/Storefront";
import { useKho, vuaXem } from "../store";
import useTai from "../useTai";

function FormDanhGia({ ma, cuaToi, daLuu }) {
  const [soSao, setSoSao] = useState(cuaToi?.so_sao || 5);
  const [noiDung, setNoiDung] = useState(cuaToi?.noi_dung || "");
  const [loi, setLoi] = useState(null);
  const gui = async (e) => {
    e.preventDefault();
    try {
      await api.danhGia(ma, soSao, noiDung);
      setLoi(null);
      daLuu();
    } catch (err) {
      setLoi(err.message);
    }
  };
  return (
    <form className="form-danh-gia-react" onSubmit={gui}>
      <h3>{cuaToi ? "Sửa đánh giá của bạn" : "Viết đánh giá"}</h3>
      <label>Số sao{" "}
        <select className="o-chon" value={soSao} onChange={(e) => setSoSao(Number(e.target.value))}>
          {[5, 4, 3, 2, 1].map((s) => <option key={s} value={s}>{"★".repeat(s)}</option>)}
        </select>
      </label>
      <Truong nhan="Cảm nhận về cuốn sách" nhieuDong value={noiDung} onChange={(e) => setNoiDung(e.target.value)} rows={3} maxLength={2000} required />
      {loi && <p className="thong-bao thong-bao--loi" role="alert">{loi}</p>}
      <button type="submit" className="nut nut--chinh">Lưu đánh giá</button>
    </form>
  );
}

export default function BookDetail() {
  const ma = Number(useParams().ma);
  const { hash } = useLocation();
  const dieuHuong = useNavigate();
  const { khach, themVaoGio } = useKho();
  const [soLuong, setSoLuong] = useState(1);
  const [daThem, setDaThem] = useState(false);
  const { duLieu: d, dangTai, loi, taiLai } = useTai(() => api.chiTietSach(ma, vuaXem.lay()), [ma, khach?.ma]);
  const giam = d ? phanTramGiam(d.sach) : 0;

  useEffect(() => {
    if (d) vuaXem.ghi(ma);
    setDaThem(false);
  }, [d, ma]);

  useEffect(() => {
    if (!dangTai && d?.bai_review && hash === "#tieu-de-review-nha-sach") {
      document.getElementById("tieu-de-review-nha-sach")?.scrollIntoView();
    }
  }, [d, dangTai, hash]);

  return (
    <TrangThaiTai dangTai={dangTai} loi={loi}>
      {d && (
        <>
          <nav className="duong-dan" aria-label="Đường dẫn">
            <Link to="/">Trang chủ</Link><span className="duong-dan__ngan" aria-hidden="true">/</span>
            <Link to="/sach">Kho sách</Link><span className="duong-dan__ngan" aria-hidden="true">/</span>
            <span className="duong-dan__hien-tai">{d.sach.tieu_de}</span>
          </nav>
          <section className="chi-tiet-khung" aria-label="Thông tin sách">
            <div className="chi-tiet__cot-bia"><Cover sach={d.sach} co="lon" /></div>
            <div className="chi-tiet__cot-thong-tin">
              <div className="chi-tiet__dau-sach">
                {d.danh_muc && <Link className="chi-tiet__dm" to={`/sach?danh_muc=${d.danh_muc.duong_dan}`}>{d.danh_muc.ten}</Link>}
                <h1 className="chi-tiet__tieu-de">{d.sach.tieu_de}</h1>
                <p className="chi-tiet__tac-gia">Tác giả: <Link className="link-tac-gia" to={`/sach?tac_gia=${encodeURIComponent(d.sach.tac_gia)}`}><strong>{d.sach.tac_gia}</strong></Link></p>
                <div className="chi-tiet__danh-gia">
                  <a href="#tieu-de-danh-gia" className="chi-tiet__neo-sao">{d.sach.so_danh_gia > 0 ? `★ ${d.sach.diem_tb.toFixed(1)} (${d.sach.so_danh_gia} đánh giá)` : "Chưa có đánh giá"}</a>
                  {d.bai_review && <a href="#tieu-de-review-nha-sach" className="chi-tiet__chip-review">Đọc review của nhà sách ↓</a>}
                </div>
              </div>
              <div className="chi-tiet__mua">
                <div className="chi-tiet__hop-gia">
                  <span className="chi-tiet__gia">{tien(d.sach.gia)}</span>
                  {d.sach.gia_bia > d.sach.gia && <span className="chi-tiet__gia-bia">{tien(d.sach.gia_bia)}</span>}
                  {giam > 0 && <span className="the-giam-gia">-{giam}%</span>}
                </div>
                <p className="chi-tiet__ton-kho"><span className={`nhan ${d.sach.ton_kho > 0 ? "nhan--tot" : "nhan--loi"}`}>{d.sach.ton_kho > 0 ? `Còn hàng • ${d.sach.ton_kho} cuốn sẵn kho` : "Tạm hết hàng"}</span></p>
                {d.sach.ton_kho > 0 && (
                  <div className="form-them-chi-tiet">
                    <div className="nhap-so-luong">
                      <label htmlFor="sl-chi-tiet" className="nhap-so-luong__nhan">Số lượng</label>
                      <div className="stepper">
                        <button type="button" className="stepper__nut" disabled={soLuong <= 1} aria-label="Giảm số lượng" onClick={() => setSoLuong(soLuong - 1)}>−</button>
                        <input id="sl-chi-tiet" className="stepper__o" type="number" min={1} max={d.sach.ton_kho} value={soLuong}
                          onChange={(e) => setSoLuong(Math.max(1, Math.min(d.sach.ton_kho, Math.trunc(Number(e.target.value)) || 1)))} />
                        <button type="button" className="stepper__nut" disabled={soLuong >= d.sach.ton_kho} aria-label="Tăng số lượng" onClick={() => setSoLuong(soLuong + 1)}>+</button>
                      </div>
                    </div>
                    <div className="form-them-chi-tiet__nut">
                      <button type="button" className="nut nut--chinh nut--lon" onClick={() => { themVaoGio(ma, soLuong); dieuHuong("/dat-hang"); }}>Mua ngay</button>
                      <button type="button" className="nut nut--vien-nhan nut--lon" onClick={() => { themVaoGio(ma, soLuong); setDaThem(true); }}><BieuTuongGio /> Thêm vào giỏ</button>
                    </div>
                  </div>
                )}
              </div>
              {daThem && <p className="thong-bao thong-bao--tot" role="status">Đã thêm vào giỏ. <Link to="/gio-hang">Xem giỏ hàng</Link></p>}
              <dl className="bang-thong-so">
                {[["Nhà xuất bản", d.sach.nha_xuat_ban], ["Năm xuất bản", d.sach.nam_xuat_ban], ["Số trang", d.sach.so_trang]]
                  .filter(([, giaTri]) => giaTri).map(([nhan, giaTri]) => (
                    <div className="thong-so__muc" key={nhan}>
                      <dt className="thong-so__nhan">{nhan}</dt><dd className="thong-so__gia-tri">{giaTri}</dd>
                    </div>
                  ))}
              </dl>
            </div>
          </section>
          {d.sach.mo_ta && <section className="hop-trang tieu-de-co-khoang"><h2 className="hop-trang__tieu-de">Giới thiệu nội dung</h2><p className="mo-ta-sach">{d.sach.mo_ta}</p></section>}
          {d.bai_review && (
            <section className="review-nha-sach" aria-labelledby="tieu-de-review-nha-sach">
              <div className="review-nha-sach__dau"><span className="review-nha-sach__nhan">Review của nhà sách</span></div>
              <h2 className="review-nha-sach__tieu-de" id="tieu-de-review-nha-sach">{d.bai_review.tieu_de}</h2>
              <p className="review-nha-sach__noi-dung noi-dung-review-react">{d.bai_review.noi_dung}</p>
              <footer className="review-nha-sach__chan">
                <span className="review-nha-sach__nguon">Nhà Sách Tri Thức</span>
                {d.bai_review.tac_gia_review && <span className="review-nha-sach__but-danh">Biên tập: {d.bai_review.tac_gia_review}</span>}
              </footer>
            </section>
          )}
          <section className="hop-trang">
            <h2 className="hop-trang__tieu-de" id="tieu-de-danh-gia">Đánh giá của bạn đọc</h2>
            {d.danh_gia.length === 0 && <div className="trang-thai-trong"><p className="trang-thai-trong__tieu-de">Chưa có đánh giá nào</p></div>}
            <div className="ds-danh-gia">
            {d.danh_gia.map((x) => (
              <article key={x.danh_gia.ma} className="muc-danh-gia">
                <div className="muc-danh-gia__dau">
                  <div className="muc-danh-gia__nguoi">
                    <span className="muc-danh-gia__avt" aria-hidden="true">{(x.ten_khach || "K").slice(0, 1).toUpperCase()}</span>
                    <div><strong className="muc-danh-gia__ten">{x.ten_khach}</strong> <span className="sao-hang sao-diem">{"★".repeat(x.danh_gia.so_sao)}</span></div>
                  </div>
                  <span className="muc-danh-gia__ngay">{ngay(x.danh_gia.tao_luc)}</span>
                </div>
                <p className="muc-danh-gia__noi-dung">{x.danh_gia.noi_dung}</p>
              </article>
            ))}
            </div>
            {!khach && <p className="phu-de-trang"><Link className="link-tac-gia" to={`/dang-nhap?tiep=/sach/${ma}`}>Đăng nhập</Link> để đánh giá sách bạn đã mua.</p>}
            {khach && !d.co_the_danh_gia && <p className="phu-de-trang">Bạn cần mua sách này trước khi đánh giá.</p>}
            {khach && d.co_the_danh_gia && <FormDanhGia key={ma} ma={ma} cuaToi={d.danh_gia_cua_toi} daLuu={taiLai} />}
          </section>
          {d.cung_tac_gia.length > 0 && <section className="muc-trang"><div className="dau-muc"><h2 className="dau-muc__tieu-de">Cùng tác giả {d.sach.tac_gia}</h2></div><LuoiSach ds={d.cung_tac_gia} /></section>}
          {d.lien_quan.length > 0 && <section className="muc-trang"><div className="dau-muc"><h2 className="dau-muc__tieu-de">Sách cùng thể loại</h2></div><LuoiSach ds={d.lien_quan} /></section>}
          {d.vua_xem?.length > 0 && <section className="muc-trang"><div className="dau-muc"><h2 className="dau-muc__tieu-de">Bạn vừa xem gần đây</h2></div><LuoiSach ds={d.vua_xem} /></section>}
        </>
      )}
    </TrangThaiTai>
  );
}
