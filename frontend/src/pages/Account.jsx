import { useState } from "react";
import { Link, Navigate, useLocation, useParams, useSearchParams } from "react-router-dom";
import { api, ngay, tien } from "../api";
import Cover from "../components/Cover";
import { TrangThaiTai } from "../components/Layout";
import { DuongDan, NhanDon, Truong } from "../components/Storefront";
import { useKho } from "../store";
import useTai from "../useTai";
import { TongTien } from "./Cart";

function CanDangNhap({ children }) {
  const { khach, sanSang } = useKho();
  const viTri = useLocation();
  if (!sanSang) return <p className="dang-tai">Đang tải…</p>;
  if (!khach) return <Navigate to={`/dang-nhap?tiep=${encodeURIComponent(viTri.pathname)}`} replace />;
  return children;
}

function HoSo() {
  const { khach, setKhach, dangXuat } = useKho();
  const [form, setForm] = useState({ ho_ten: khach.ho_ten, dien_thoai: khach.dien_thoai, dia_chi: khach.dia_chi });
  const [thongBao, setThongBao] = useState(null);
  const [loiTruong, setLoiTruong] = useState({});
  const { duLieu: don } = useTai(() => api.donCuaToi(""), []);
  const gui = async (e) => {
    e.preventDefault();
    try {
      setKhach((await api.suaHoSo(form)).khach);
      setThongBao({ loai: "tot", chu: "Đã cập nhật hồ sơ." });
      setLoiTruong({});
    } catch (err) {
      setThongBao({ loai: "loi", chu: err.message });
      setLoiTruong(err.loiTruong || {});
    }
  };
  return (
    <>
      <DuongDan hienTai="Tài khoản" />
      <section className="the-ho-so" aria-label="Thông tin tài khoản">
        <div className="the-ho-so__nguoi">
          <span className="the-ho-so__avt" aria-hidden="true">{khach.ho_ten.slice(0, 1).toUpperCase()}</span>
          <div>
            <h1 className="the-ho-so__ten">{khach.ho_ten}</h1>
            <p className="the-ho-so__phu">{khach.email}{khach.dien_thoai && ` • ${khach.dien_thoai}`}</p>
            {khach.dia_chi && <p className="the-ho-so__phu">{khach.dia_chi}</p>}
          </div>
        </div>
        <div className="the-ho-so__hanh-dong">
          <Link to="/don-hang" className="nut nut--chinh">Xem đơn hàng{don && ` (${don.dem[""] ?? don.don.length})`}</Link>
          <button type="button" className="nut nut--phu" onClick={dangXuat}>Đăng xuất</button>
        </div>
      </section>
      <section className="hop-trang" aria-labelledby="sua-ho-so">
        <h2 className="hop-trang__tieu-de" id="sua-ho-so">Thông tin giao hàng mặc định</h2>
        <form onSubmit={gui}>
          <div className="luoi-form-2">
            <Truong nhan="Họ và tên" autoComplete="name" value={form.ho_ten ?? ""} loi={loiTruong.ho_ten}
              onChange={(e) => setForm({ ...form, ho_ten: e.target.value })} required />
            <Truong nhan="Số điện thoại" type="tel" autoComplete="tel" value={form.dien_thoai ?? ""} loi={loiTruong.dien_thoai}
              onChange={(e) => setForm({ ...form, dien_thoai: e.target.value })} required />
          </div>
          <Truong nhan="Địa chỉ giao hàng mặc định" autoComplete="street-address" value={form.dia_chi ?? ""} loi={loiTruong.dia_chi}
            onChange={(e) => setForm({ ...form, dia_chi: e.target.value })} />
          {thongBao && <p className={`thong-bao thong-bao--${thongBao.loai}`} role="status">{thongBao.chu}</p>}
          <button type="submit" className="nut nut--chinh">Lưu thông tin</button>
        </form>
      </section>
    </>
  );
}

const TAB = [["", "Tất cả"], ["cho_thanh_toan", "Chờ thanh toán"], ["dang_giao", "Đang giao"], ["hoan_thanh", "Hoàn thành"], ["da_huy", "Đã hủy"]];
const TIEN_TRINH = [["cho_thanh_toan", "Đặt hàng"], ["dang_giao", "Đang giao"], ["hoan_thanh", "Hoàn thành"]];

function TienTrinh({ don, nho = false }) {
  const buoc = TIEN_TRINH.findIndex(([ma]) => ma === don.trang_thai);
  if (buoc < 0) return null;
  const lop = nho ? "tien-trinh-nho__buoc" : "buoc-don";
  return (
    <ol className={nho ? "tien-trinh-nho" : "tien-trinh-don tien-trinh-don-react"} aria-label="Tiến độ đơn hàng">
      {TIEN_TRINH.map(([ma, ten], i) => (
        <li key={ma} className={`${lop}${i < buoc ? ` ${lop}--qua` : i === buoc ? ` ${lop}--hien-tai` : ""}`} aria-current={i === buoc ? "step" : undefined}>
          <span className={nho ? "tien-trinh-nho__diem" : "buoc-don__so"} aria-hidden="true"><span>{i < buoc ? "✓" : i + 1}</span></span>
          <span className={nho ? "tien-trinh-nho__nhan" : "buoc-don__ten"}>{ten}</span>
        </li>
      ))}
    </ol>
  );
}

function DonCuaToi() {
  const [thamSo, setThamSo] = useSearchParams();
  const loc = thamSo.get("loc") || "";
  const { duLieu, dangTai, loi } = useTai(() => api.donCuaToi(loc), [loc]);
  return (
    <>
      <DuongDan hienTai="Đơn hàng của tôi" />
      <div className="dau-muc dau-muc-don-khach">
        <div>
          <h1 className="tieu-de-trang">Đơn hàng của tôi</h1>
          <p className="phu-de-trang">Theo dõi tiến độ giao hàng, xem mã QR chuyển khoản hoặc hủy đơn trong thời gian cho phép.</p>
        </div>
        <div className="dau-muc-don-khach__link">
          <Link to="/tai-khoan" className="nut nut--phu nut--nho">Thông tin tài khoản</Link>
          <Link to="/sach" className="nut nut--vien-nhan nut--nho">Mua thêm sách →</Link>
        </div>
      </div>
      <nav className="tab-don" aria-label="Lọc đơn hàng theo trạng thái">
        <ul className="tab-don__ds">
          {TAB.map(([g, n]) => (
            <li className="tab-don__muc-boc" key={g}>
              <button type="button" className={`tab-don__muc${g === loc ? " tab-don__muc--chon" : ""}`}
                aria-pressed={g === loc} onClick={() => setThamSo(g ? { loc: g } : {})}>
                {n}{duLieu && <span className="tab-don__dem">{duLieu.dem[g] ?? 0}</span>}
              </button>
            </li>
          ))}
        </ul>
      </nav>
      <TrangThaiTai dangTai={dangTai} loi={loi}>
        {duLieu?.don.length === 0 && (
          <div className="trang-thai-trong trang-thai-trong--don">
            <h2 className="trang-thai-trong__tieu-de">{loc ? "Không có đơn ở trạng thái này" : "Chưa có đơn hàng"}</h2>
            <div className="trang-thai-trong--don__nut">
              {loc && <Link to="/don-hang" className="nut nut--phu">Xem tất cả đơn hàng</Link>}
              <Link to="/sach" className="nut nut--chinh">Khám phá kho sách</Link>
            </div>
          </div>
        )}
        <div className="ds-don-khach">
          {duLieu?.don.map((d) => (
            <article className="the-don-khach" key={d.ma}>
              <div className="the-don-khach__dau">
                <div className="the-don-khach__dinh-danh">
                  <Link to={`/don-hang/${d.ma_tra_cuu}`} className="the-don-khach__ma">#{d.ma_tra_cuu}</Link>
                  <span className="the-don-khach__ngay">{ngay(d.tao_luc)}</span>
                </div>
                <NhanDon don={d} thanhToan />
              </div>
              <TienTrinh don={d} nho />
              <div className="the-don-khach__muc">
                {d.muc?.slice(0, 3).map((m) => <MucDon key={m.ma_sach} muc={m} />)}
                {d.muc?.length > 3 && <div className="the-don-khach__them">Và {d.muc.length - 3} tựa sách khác</div>}
              </div>
              <div className="the-don-khach__chan">
                <div className="the-don-khach__tt-tien">{d.nhan_phuong_thuc} • Tổng tiền: <strong className="the-don-khach__tong">{tien(d.tong)}</strong></div>
                <Link to={`/don-hang/${d.ma_tra_cuu}`} className="nut nut--vien-nhan nut--nho">Xem chi tiết →</Link>
              </div>
            </article>
          ))}
        </div>
      </TrangThaiTai>
    </>
  );
}

function MucDon({ muc }) {
  const link = `/sach/${muc.ma_sach}`;
  return (
    <div className="muc-don-hang">
      <Link to={link} className="muc-don-hang__bia" aria-label={muc.tieu_de}><Cover sach={{ ...muc, ma: muc.ma_sach }} nho /></Link>
      <div className="muc-don-hang__thong-tin">
        <Link to={link} className="muc-don-hang__ten">{muc.tieu_de}</Link>
        <div className="muc-don-hang__chi-tiet">{tien(muc.don_gia)} × {muc.so_luong} cuốn</div>
      </div>
      <strong className="muc-don-hang__tien">{tien(muc.thanh_tien)}</strong>
    </div>
  );
}

function ChiTietDon({ vangLai = false }) {
  const { ma } = useParams();
  const moiDat = useLocation().state?.moiDat;
  const { duLieu: d, dangTai, loi, taiLai } = useTai(() => (vangLai ? api.donVangLai : api.chiTietDon)(ma), [ma, vangLai]);
  const [loiHuy, setLoiHuy] = useState(null);
  const huy = async () => {
    if (!window.confirm("Bạn chắc chắn muốn hủy đơn này?")) return;
    try {
      await (vangLai ? api.huyDonVangLai : api.huyDon)(ma);
      taiLai();
    } catch (err) {
      setLoiHuy(err.message);
    }
  };
  return (
    <TrangThaiTai dangTai={dangTai} loi={loi}>
      {d && (
        <>
          <DuongDan muc={vangLai ? [] : [["/don-hang", "Đơn hàng của tôi"]]} hienTai={`#${d.ma_tra_cuu}`} />
          {moiDat && <p className="thong-bao thong-bao--tot" role="status">Đặt hàng thành công!</p>}
          {vangLai && <p className="thong-bao">Lưu đường dẫn của trang này để xem lại đơn hàng.</p>}
          <section className="banner-ma-don" aria-label="Mã đơn hàng">
            <div>
              <h1 className="don-hang__tieu-de">Đơn hàng #{d.ma_tra_cuu}</h1>
              <div className="don-hang__thoi-gian">Đặt lúc {ngay(d.tao_luc)}</div>
              <div className="ma-tra-cuu-hop">Mã tra cứu <span className="ma-tra-cuu-hop__ma">{d.ma_tra_cuu}</span></div>
            </div>
            <NhanDon don={d} thanhToan />
          </section>
          <TienTrinh don={d} />
          {d.qr_svg && !d.da_thanh_toan && d.trang_thai === "cho_thanh_toan" && (
            <section className="hop-qr" aria-label="Thông tin chuyển khoản mã QR">
              <div className="hop-qr__khung" dangerouslySetInnerHTML={{ __html: d.qr_svg }} />
              <div>
                <span className="nhan nhan--canh-bao">Chờ thanh toán chuyển khoản</span>
                <h2 className="hop-trang__tieu-de">Quét mã QR để thanh toán</h2>
                <dl className="bang-ngan-hang">
                  {[["Ngân hàng", d.ngan_hang?.ten], ["Số tài khoản", d.ngan_hang?.so_tk],
                    ["Chủ tài khoản", d.ngan_hang?.chu_tk], ["Số tiền", tien(d.tong)],
                    ["Nội dung chuyển khoản", d.ngan_hang?.noi_dung_ck]]
                    .filter(([, giaTri]) => giaTri).map(([nhan, giaTri]) => (
                      <div className="bang-ngan-hang__dong" key={nhan}>
                        <dt className="bang-ngan-hang__nhan">{nhan}</dt><dd className="bang-ngan-hang__gia-tri">{giaTri}</dd>
                      </div>
                    ))}
                </dl>
              </div>
            </section>
          )}
          <div className="bo-cuc-2-cot">
            <section className="hop-trang">
              <h2 className="hop-trang__tieu-de">Sách trong đơn hàng ({d.muc.length})</h2>
              <div className="ds-muc-don">{d.muc.map((m) => <MucDon key={m.ma_sach} muc={m} />)}</div>
              <TongTien xem={d} />
            </section>
            <aside className="hop-trang">
              <h2 className="hop-trang__tieu-de">Thông tin giao hàng</h2>
              <dl className="bang-ngan-hang">
                {[["Người nhận", d.ho_ten], ["Điện thoại", d.dien_thoai], ["Địa chỉ", d.dia_chi],
                  ["Ghi chú", d.ghi_chu], ["Thanh toán", d.nhan_phuong_thuc], ["Cập nhật lúc", ngay(d.cap_nhat_luc)]]
                  .filter(([, giaTri]) => giaTri).map(([nhan, giaTri]) => (
                    <div className="bang-ngan-hang__dong" key={nhan}>
                      <dt className="bang-ngan-hang__nhan">{nhan}</dt><dd className="bang-ngan-hang__gia-tri">{giaTri}</dd>
                    </div>
                  ))}
              </dl>
              <Link to="/sach" className="nut nut--chinh nut--rong">Tiếp tục mua sách</Link>
              {loiHuy && <p className="thong-bao thong-bao--loi" role="alert">{loiHuy}</p>}
              {d.co_the_huy && (
                <div className="hop-huy-don-khach">
                  <h3 className="hop-huy-don-khach__tieu-de">Hủy đơn hàng</h3>
                  <button type="button" className="nut nut--phu nut--rong nut-huy-don" onClick={huy}>Hủy đơn</button>
                </div>
              )}
            </aside>
          </div>
        </>
      )}
    </TrangThaiTai>
  );
}

export const Profile = () => <CanDangNhap><HoSo /></CanDangNhap>;
export const MyOrders = () => <CanDangNhap><DonCuaToi /></CanDangNhap>;
export const OrderDetail = () => <CanDangNhap><ChiTietDon /></CanDangNhap>;
export const GuestOrder = () => <ChiTietDon vangLai />;
