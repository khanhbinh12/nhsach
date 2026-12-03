import { Link, useNavigate } from "react-router-dom";
import { api, tien } from "../api";
import { BieuTuongGio, LuoiSach, phanTramGiam } from "../components/BookCard";
import Cover from "../components/Cover";
import { TrangThaiTai } from "../components/Layout";
import { useTieuDe } from "../components/Storefront";
import { useKho, vuaXem } from "../store";
import useTai from "../useTai";

function NoiBat({ sach, tieuDiem }) {
  const { themVaoGio } = useKho();
  const dieuHuong = useNavigate();
  if (!sach) {
    return (
      <section className="khung bang-hinh-vung" aria-label="Sách nổi bật và tiêu điểm">
        <div className="trang-thai-trong">
          <h1 className="trang-thai-trong__tieu-de">Chào mừng đến với Nhà Sách Tri Thức</h1>
          <p className="trang-thai-trong__mo-ta">Khám phá hàng trăm đầu sách chọn lọc thuộc nhiều thể loại hấp dẫn.</p>
        </div>
      </section>
    );
  }
  const link = `/sach/${sach.ma}`;
  const giam = phanTramGiam(sach);
  return (
    <section className="khung bang-hinh-vung" aria-label="Sách nổi bật và tiêu điểm">
      <div className={`hero-moi${tieuDiem.length ? "" : " hero-moi--don"}`}>
        <div className="bang-hinh">
          <div className="bang-hinh__san-khau">
            <Link to={link} className="bang-hinh__bia-boc" aria-label={`Xem sách ${sach.tieu_de}`}><Cover sach={sach} co="lon" /></Link>
          </div>
          <div className="bang-hinh__noi-dung">
            <div className="bang-hinh__nhan-hang">
              <span className="nhan-noi-bat"><span className="nhan-noi-bat__cham" aria-hidden="true" />Nổi bật tuần này</span>
              {sach.co_review && <span className="nhan-review">Có review</span>}
            </div>
            <h1 className="bang-hinh__tieu-de"><Link to={link}>{sach.tieu_de}</Link></h1>
            <div className="bang-hinh__thong-tin">
              {sach.tac_gia && <Link className="bang-hinh__tac-gia" to={`/sach?tac_gia=${encodeURIComponent(sach.tac_gia)}`}>{sach.tac_gia}</Link>}
              {sach.so_danh_gia > 0 && <><span aria-hidden="true">•</span><span className="bang-hinh__sao-gon">★ {(sach.diem_tb || 0).toFixed(1)} ({sach.so_danh_gia})</span></>}
            </div>
            {sach.mo_ta && <p className="bang-hinh__mo-ta">{sach.mo_ta}</p>}
            <div className="bang-hinh__gia-hang">
              <span className="bang-hinh__gia">{tien(sach.gia)}</span>
              {sach.gia_bia > sach.gia && <span className="bang-hinh__gia-bia">{tien(sach.gia_bia)}</span>}
              {giam > 0 && <span className="the-giam-gia">-{giam}%</span>}
            </div>
          </div>
          <div className="bang-hinh__hanh-dong">
            {sach.ton_kho > 0 ? (
              <>
                <button type="button" className="nut nut--chinh" onClick={() => themVaoGio(sach, 1, { imLang: true }) && dieuHuong("/dat-hang")}>Mua ngay</button>
                <button type="button" className="nut nut--vien-nhan" onClick={() => themVaoGio(sach)}><BieuTuongGio /> Thêm vào giỏ</button>
              </>
            ) : <button type="button" className="nut nut--phu" disabled>Tạm hết hàng</button>}
            <Link to={link} className="nut nut--nhe bang-hinh__xem-them">Chi tiết →</Link>
          </div>
        </div>
        {tieuDiem.length > 0 && (
          <aside className="cot-tieu-diem" aria-label="Đáng chú ý tuần này">
            <div className="cot-tieu-diem__dau">
              <h2 className="cot-tieu-diem__tieu-de">Đáng chú ý tuần này</h2>
              <Link to="/sach" className="cot-tieu-diem__xem">Tất cả →</Link>
            </div>
            <div className="cot-tieu-diem__ds">
              {tieuDiem.slice(0, 3).map((s) => {
                const giam = phanTramGiam(s);
                return (
                  <Link key={s.ma} to={`/sach/${s.ma}`} className="muc-tieu-diem">
                    <div className="muc-tieu-diem__bia"><Cover sach={s} nho /></div>
                    <div className="muc-tieu-diem__thong-tin">
                      <div className="muc-tieu-diem__ten">{s.tieu_de}</div>
                      <div className="muc-tieu-diem__tac-gia">{s.tac_gia}</div>
                      <div className="muc-tieu-diem__gia-hang">
                        <span className="muc-tieu-diem__gia">{tien(s.gia)}</span>
                        {giam > 0 && <span className="the-giam-gia">-{giam}%</span>}
                      </div>
                    </div>
                  </Link>
                );
              })}
            </div>
          </aside>
        )}
      </div>
    </section>
  );
}

function KeSach({ id, tieuDe, moTa, link, nhanLink, lop = "", children }) {
  return (
    <section className={`muc-trang ${lop}`} aria-labelledby={id}>
      <div className="khung">
        <div className="dau-muc">
          <div>
            <h2 id={id} className="dau-muc__tieu-de">{tieuDe}</h2>
            <p className="dau-muc__phu">{moTa}</p>
          </div>
          {link && <Link to={link} className="xem-them">{nhanLink} →</Link>}
        </div>
        {children}
      </div>
    </section>
  );
}

function GocReview({ ds }) {
  const { themVaoGio } = useKho();
  return (
    <KeSach id="tieu-de-goc-review" tieuDe="Góc review từ Tri Thức" moTa="Điểm sách có bài viết biên tập giúp bạn chọn đúng cuốn hợp gu" link="/sach?co_review=1" nhanLink="Xem tất cả sách có review">
      <div className="luoi-goc-review">
        {ds.map(({ sach, trich }) => {
          const link = `/sach/${sach.ma}`;
          return (
            <article key={sach.ma} className="the-goc-review">
              <Link to={link} className="the-goc-review__bia" aria-label={`Xem sách ${sach.tieu_de}`}><Cover sach={sach} /></Link>
              <div className="the-goc-review__noi-dung">
                <span className="nhan-review">Review của nhà sách</span>
                <h3 className="the-goc-review__tieu-de"><Link to={link}>{sach.tieu_de}</Link></h3>
                <p className="the-goc-review__tac-gia">{sach.tac_gia}</p>
                {trich && <p className="the-goc-review__trich">“{trich}”</p>}
                <div className="the-goc-review__chan">
                  <span className="the-sach__gia">{tien(sach.gia)}</span>
                  <div className="the-goc-review__nut">
                    <Link to={`${link}#tieu-de-review-nha-sach`} className="nut nut--phu nut--nho">Đọc review</Link>
                    {sach.ton_kho > 0 && <button type="button" className="nut nut--vien-nhan nut--nho" onClick={() => themVaoGio(sach)}>+ Giỏ</button>}
                  </div>
                </div>
              </div>
            </article>
          );
        })}
      </div>
    </KeSach>
  );
}

export default function Home() {
  useTieuDe("Nhà Sách Tri Thức — Mua sách trực tuyến, giao nhanh toàn quốc");
  const { duLieu: d, dangTai, loi } = useTai(() => api.trangChu(vuaXem.lay()), []);
  const banChay = d?.ten_khoi === "Bán chạy";
  return (
    <TrangThaiTai dangTai={dangTai} loi={loi}>
      {d && (
        <>
          <NoiBat sach={d.noi_bat} tieuDiem={d.tieu_diem} />
          <KeSach id="tieu-de-ban-chay" tieuDe={d.ten_khoi || "Bán chạy"} lop="muc-trang--dau"
            moTa={banChay ? "Những đầu sách được độc giả đặt mua nhiều nhất trong 30 ngày qua" : "Tuyển chọn những tựa sách đáng đọc nhất đang sẵn hàng tại Tri Thức"}
            link={banChay ? "/sach?sap_xep=ban_chay" : "/sach"} nhanLink={banChay ? "Xem bảng xếp hạng" : "Xem tất cả sách"}>
            <LuoiSach ds={d.ban_chay} xepHang={banChay} />
          </KeSach>
          {d.uu_dai.length > 0 && (
            <KeSach id="tieu-de-uu-dai" tieuDe="Ưu đãi nổi bật" lop="muc-trang--trang"
              moTa="Mức giá tốt hơn giá bìa — tiết kiệm ngay khi đặt mua hôm nay" link="/sach?giam_gia=1&sap_xep=giam_sau" nhanLink="Xem tất cả ưu đãi">
              <LuoiSach ds={d.uu_dai} />
            </KeSach>
          )}
          {d.goc_review.length > 0 && <GocReview ds={d.goc_review} />}
          {d.sach_moi.length > 0 && (
            <KeSach id="tieu-de-sach-moi" tieuDe="Sách mới lên kệ" lop="muc-trang--trang"
              moTa="Những đầu sách mới nhập đa dạng thể loại, sẵn sàng giao ngay" link="/sach?sap_xep=moi" nhanLink="Xem tất cả sách mới">
              <LuoiSach ds={d.sach_moi} />
            </KeSach>
          )}
          {d.vua_xem.length > 0 && (
            <KeSach id="tieu-de-vua-xem" tieuDe="Bạn vừa xem gần đây" moTa="Quay lại nhanh những cuốn sách bạn đã mở xem trước đó">
              <LuoiSach ds={d.vua_xem.slice(0, 4)} />
            </KeSach>
          )}
          <CuoiTrangChu />
        </>
      )}
    </TrangThaiTai>
  );
}

function CuoiTrangChu() {
  const { khach } = useKho();
  return (
    <section className="khung vung-cuoi-trang" aria-label="Cam kết dịch vụ và thành viên">
      <div className="dai-cam-ket">
        <div className="cam-ket">
          <div className="cam-ket__icon" aria-hidden="true">
            <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M3 7h11v9H3zM14 10h4l3 3v3h-7z"/>
              <circle cx="7.5" cy="18" r="1.75"/>
              <circle cx="17.5" cy="18" r="1.75"/>
            </svg>
          </div>
          <div>
            <div className="cam-ket__tieu-de">Miễn phí giao hàng</div>
            <div className="cam-ket__mo-ta">Áp dụng cho đơn từ 300.000 đ</div>
          </div>
        </div>
    
        <div className="cam-ket">
          <div className="cam-ket__icon" aria-hidden="true">
            <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2"/>
              <rect x="9" y="3" width="6" height="4" rx="1"/>
              <path d="M9 12h6M9 16h4"/>
            </svg>
          </div>
          <div>
            <div className="cam-ket__tieu-de">Theo dõi đơn trong tài khoản</div>
            <div className="cam-ket__mo-ta">Xem tiến độ giao hàng và lịch sử mua theo từng trạng thái</div>
          </div>
        </div>
    
        <div className="cam-ket">
          <div className="cam-ket__icon" aria-hidden="true">
            <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <rect x="3" y="3" width="7" height="7" rx="1"/>
              <rect x="14" y="3" width="7" height="7" rx="1"/>
              <rect x="3" y="14" width="7" height="7" rx="1"/>
              <path d="M14 14h3v3h-3zM18 18h3v3h-3zM14 20h2M20 14v2"/>
            </svg>
          </div>
          <div>
            <div className="cam-ket__tieu-de">Thanh toán linh hoạt</div>
            <div className="cam-ket__mo-ta">Trả khi nhận hàng hoặc quét mã QR</div>
          </div>
        </div>
    
        <div className="cam-ket">
          <div className="cam-ket__icon" aria-hidden="true">
            <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M3 12a9 9 0 1 0 3-6.7L3 8"/>
              <path d="M3 3v5h5"/>
            </svg>
          </div>
          <div>
            <div className="cam-ket__tieu-de">Hủy đơn chủ động</div>
            <div className="cam-ket__mo-ta">Tự hủy khi đơn chưa thanh toán và chưa giao</div>
          </div>
        </div>
      </div>
      <div className="hop-loi-moi">
        <div>
          <h2 className="hop-loi-moi__tieu-de">{khach ? `Chào ${khach.ho_ten}, xem lại hành trình đọc của bạn` : "Tạo tài khoản trong 30 giây để đặt sách và theo dõi đơn"}</h2>
          <p className="hop-loi-moi__mo-ta">{khach ? "Theo dõi trạng thái giao hàng, xem lại hóa đơn cũ và gửi đánh giá cho những cuốn sách bạn đã đọc." : "Tài khoản thành viên giúp lưu địa chỉ giao hàng, xem lại toàn bộ lịch sử đơn, tự hủy đơn khi chưa giao và gửi đánh giá sách."}</p>
        </div>
        <div className="hop-loi-moi__nut">
          {khach ? <Link to="/don-hang" className="nut nut--chinh nut--lon">Đơn hàng của tôi</Link> : (
            <>
              <Link to="/dang-ky" className="nut nut--chinh nut--lon">Tạo tài khoản miễn phí</Link>
              <Link to="/sach" className="nut nut--phu nut--lon">Khám phá kho sách</Link>
            </>
          )}
        </div>
      </div>
    </section>
  );
}
