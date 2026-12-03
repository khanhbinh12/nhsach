import { useEffect, useState } from "react";
import { Link, Navigate, useLocation, useParams, useSearchParams } from "react-router-dom";
import { api, ngay, tien } from "../api";
import Cover from "../components/Cover";
import { TrangThaiTai } from "../components/Layout";
import { DuongDan, NhanDon, NutSaoChep, Truong, useTieuDe } from "../components/Storefront";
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
const TRONG_THEO_TAB = {
  "": ["Bạn chưa có đơn hàng nào", "Khi bạn đặt mua sách, toàn bộ lịch sử đơn hàng sẽ hiển thị đầy đủ tại đây."],
  cho_thanh_toan: ["Không có đơn hàng nào chờ thanh toán", "Hiện không có đơn chuyển khoản nào đang chờ bạn thanh toán."],
  dang_giao: ["Không có đơn hàng nào đang giao", "Hiện chưa có đơn hàng nào đang trên đường giao đến bạn."],
  hoan_thanh: ["Chưa có đơn hàng hoàn thành", "Các đơn hàng đã giao thành công sẽ xuất hiện tại mục này."],
  da_huy: ["Không có đơn hàng nào đã hủy", "Bạn chưa có đơn hàng nào bị hủy trong lịch sử mua sắm."],
};
const BUOC = { cho_thanh_toan: 1, dang_giao: 2, hoan_thanh: 3 };

// Tiến độ 3 bước; đơn hoàn thành thì cả 3 bước đều ✓ như template cũ.
function TienTrinh({ don, nho = false }) {
  const hienTai = BUOC[don.trang_thai];
  if (!hienTai) return null;
  const lop = nho ? "tien-trinh-nho__buoc" : "buoc-don";
  const cacBuoc = [[1, don.trang_thai === "cho_thanh_toan" ? "Chờ thanh toán" : "Đã đặt"], [2, "Đang giao"], [3, "Hoàn thành"]];
  return (
    <ol className={nho ? "tien-trinh-nho" : "tien-trinh-don tien-trinh-don-react"} aria-label={nho ? `Tiến độ đơn #${don.ma_tra_cuu}` : "Tiến độ đơn hàng"}>
      {cacBuoc.map(([so, ten]) => {
        const qua = hienTai > so || (hienTai === 3 && so === 3);
        const dangO = hienTai === so && hienTai !== 3;
        return (
          <li key={so} className={`${lop}${qua ? ` ${lop}--qua` : dangO ? ` ${lop}--hien-tai` : ""}`} aria-current={hienTai === so ? "step" : undefined}>
            {nho ? <span className="tien-trinh-nho__diem" aria-hidden="true">{qua ? "✓" : so}</span>
              : <span className="buoc-don__so"><span>{qua ? "✓" : so}</span></span>}
            <span className={nho ? "tien-trinh-nho__nhan" : "buoc-don__ten"}>{ten}</span>
          </li>
        );
      })}
    </ol>
  );
}

function DonCuaToi() {
  useTieuDe("Đơn hàng của tôi — Nhà Sách Tri Thức");
  const [thamSo, setThamSo] = useSearchParams();
  const loc = thamSo.get("loc") || "";
  const { duLieu, dangTai, loi } = useTai(() => api.donCuaToi(loc), [loc]);
  const [tdTrong, mtTrong] = TRONG_THEO_TAB[loc] || TRONG_THEO_TAB[""];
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
                aria-current={g === loc ? "page" : undefined} onClick={() => setThamSo(g ? { loc: g } : {})}>
                {n}{duLieu && <span className="tab-don__dem">{duLieu.dem[g] ?? 0}</span>}
              </button>
            </li>
          ))}
        </ul>
      </nav>
      <TrangThaiTai dangTai={dangTai && !duLieu} loi={loi}>
        {duLieu?.don.length === 0 && (
          <div className="trang-thai-trong trang-thai-trong--don">
            <h2 className="trang-thai-trong__tieu-de">{tdTrong}</h2>
            <p className="trang-thai-trong__mo-ta trang-thai-trong--don__mo-ta">{mtTrong}</p>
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
      <Link to={link} className="muc-don-hang__bia" aria-label={muc.tieu_de}><Cover sach={muc} nho /></Link>
      <div className="muc-don-hang__thong-tin">
        <Link to={link} className="muc-don-hang__ten">{muc.tieu_de}</Link>
        <div className="muc-don-hang__chi-tiet">{tien(muc.don_gia)} × {muc.so_luong} cuốn</div>
      </div>
      <div className="muc-don-hang__tien">{tien(muc.thanh_tien)}</div>
    </div>
  );
}

const dinhDangGiay = (g) => `${Math.floor(g / 60)}:${String(g % 60).padStart(2, "0")}`;

// Hộp hủy đơn: đơn COD đang giao chỉ được tự hủy trong vài phút đầu, có đồng hồ đếm ngược.
function HopHuyDon({ don, huy }) {
  const [conLai, setConLai] = useState(don.huy_con_lai_giay);
  const [dongY, setDongY] = useState(false);
  const [dangGui, setDangGui] = useState(false);
  useEffect(() => {
    if (!(don.huy_con_lai_giay > 0)) return undefined;
    const moc = Date.now() + don.huy_con_lai_giay * 1000;
    const dem = setInterval(() => setConLai(Math.max(0, Math.ceil((moc - Date.now()) / 1000))), 1000);
    return () => clearInterval(dem);
  }, [don.huy_con_lai_giay]);
  const coDem = don.huy_con_lai_giay > 0;
  const hetHan = coDem && conLai <= 0;
  return (
    <div className="hop-huy-don-khach">
      <h3 className="hop-huy-don-khach__tieu-de">Hủy đơn hàng</h3>
      {coDem && !hetHan && <p className="hop-huy-don-khach__dem-nguoc">Bạn có thể hủy trong <strong>{dinhDangGiay(conLai)}</strong></p>}
      {hetHan ? <p className="hop-huy-don-khach__het-han">Đã hết thời gian tự hủy đơn hàng.</p> : (
        <>
          <p className="hop-huy-don-khach__mo-ta">
            {coDem ? "Đơn trả khi nhận hàng chỉ tự hủy được trong ít phút đầu sau khi đặt. Sách và lượt mã giảm giá sẽ được hoàn lại."
              : "Đơn chờ thanh toán chưa trả tiền có thể tự hủy. Sách và lượt mã giảm giá sẽ được hoàn lại."}
          </p>
          <form onSubmit={async (e) => { e.preventDefault(); setDangGui(true); await huy(); setDangGui(false); }}>
            <label className="hop-kiem-ql hop-kiem-ql--trang">
              <input type="checkbox" required checked={dongY} onChange={(e) => setDongY(e.target.checked)} />
              <span>Tôi muốn hủy đơn này</span>
            </label>
            <button type="submit" className="nut nut--phu nut--rong nut-huy-don" disabled={dangGui}>Hủy đơn hàng này</button>
          </form>
        </>
      )}
    </div>
  );
}

function BangThongTin({ dong }) {
  return (
    <div className="bang-ngan-hang">
      {dong.filter(Boolean).map(([nhan, giaTri, cot]) => (
        <div className={`bang-ngan-hang__dong${cot ? " bang-ngan-hang__dong--cot" : ""}`} key={nhan}>
          <span className="bang-ngan-hang__nhan">{nhan}</span><span className="bang-ngan-hang__gia-tri">{giaTri}</span>
        </div>
      ))}
    </div>
  );
}

function ChiTietDon({ vangLai = false }) {
  const { ma } = useParams();
  const moiDat = useLocation().state?.moiDat;
  const { taiLaiKhach } = useKho();
  const { duLieu: d, dangTai, loi, taiLai } = useTai(() => (vangLai ? api.donVangLai : api.chiTietDon)(ma), [ma, vangLai]);
  const [loiHuy, setLoiHuy] = useState(null);
  useTieuDe(d && `Đơn hàng #${d.ma_tra_cuu} — Nhà Sách Tri Thức`);
  const huy = async () => {
    try {
      await (vangLai ? api.huyDonVangLai : api.huyDon)(ma);
      setLoiHuy(null);
      taiLai();
      taiLaiKhach();
    } catch (err) {
      setLoiHuy(err.message);
    }
  };
  if (!d) return <TrangThaiTai dangTai={dangTai} loi={loi} />;
  const nh = d.ngan_hang;
  const tkSach = (nh?.so_tk || "").replace(/\s/g, "");
  const coTkThat = /^\d+$/.test(tkSach) && !(nh?.ten || "").toLowerCase().includes("mô phỏng");
  return (
    <>
      <DuongDan muc={vangLai ? [["/sach", "Sách"]] : [["/don-hang", "Đơn hàng"]]} hienTai={`#${d.ma_tra_cuu}`} />
      {moiDat && <div className="thong-bao thong-bao--tot tieu-de-co-khoang" role="status"><span>Đặt hàng thành công! Cảm ơn bạn đã mua sách tại Nhà Sách Tri Thức.</span></div>}
      {vangLai && (
        <div className="thong-bao tieu-de-co-khoang">
          <div>
            <strong>Lưu liên kết để theo dõi đơn</strong>
            <p>Bạn có thể mở lại đơn bằng liên kết này. Chỉ chia sẻ với người bạn tin cậy.</p>
            <NutSaoChep noiDung={window.location.href} nhan="Sao chép liên kết" lop="nut nut--phu" />
          </div>
        </div>
      )}
      <section className="banner-ma-don" aria-label="Mã đơn hàng">
        <div>
          <h1 className="don-hang__tieu-de">Đơn hàng #{d.ma_tra_cuu}</h1>
          <div className="don-hang__thoi-gian">Đặt lúc {ngay(d.tao_luc)}</div>
          <div className="ma-tra-cuu-hop">
            <span className="ma-tra-cuu-hop__nhan">Mã đơn:</span>
            <span className="ma-tra-cuu-hop__ma">{d.ma_tra_cuu}</span>
            <NutSaoChep noiDung={d.ma_tra_cuu} aria-label={`Sao chép mã đơn ${d.ma_tra_cuu}`} />
          </div>
        </div>
        <NhanDon don={d} thanhToan />
      </section>

      {d.trang_thai === "da_huy" ? (
        <div className="thong-bao thong-bao--loi thong-bao--xuong-dong tieu-de-co-khoang">
          <strong>Đơn hàng này đã bị hủy.</strong>
          <span>
            Số lượng sách và lượt mã giảm giá (nếu có) đã được hoàn lại.
            {d.da_thanh_toan && (d.da_hoan_tien ? <> <strong>Đã hoàn tiền</strong> cho đơn hàng này.</>
              : <> <strong>Đang chờ hoàn tiền</strong> — nhà sách sẽ xử lý hoàn khoản thanh toán cho bạn.</>)}
          </span>
        </div>
      ) : <TienTrinh don={d} />}

      {d.qr_svg && nh && (
        <section className="hop-qr" aria-label="Thông tin chuyển khoản mã QR">
          <div className="hop-qr__khung" dangerouslySetInnerHTML={{ __html: d.qr_svg }} />
          <div>
            <span className="nhan nhan--canh-bao">Chờ thanh toán chuyển khoản</span>
            <h2 className="hop-trang__tieu-de">Quét mã QR để thanh toán</h2>
            <p className="phu-de-trang">Mở ứng dụng ngân hàng và quét mã bên cạnh, hoặc chuyển khoản đúng thông tin sau:</p>
            <BangThongTin dong={[
              ["Ngân hàng", nh.ten],
              ["Số tài khoản", <span className="bang-ngan-hang__co-chep" key="tk"><span className="chu-ma">{nh.so_tk}</span>
                {coTkThat && <NutSaoChep noiDung={tkSach} aria-label="Sao chép số tài khoản" />}</span>],
              ["Chủ tài khoản", nh.chu_tk],
              ["Số tiền", <span className="chu-nhan" key="tien">{tien(d.tong)}</span>],
              ["Nội dung chuyển khoản", <span className="bang-ngan-hang__co-chep" key="nd"><span className="chu-ma chu-nhan">{nh.noi_dung_ck}</span>
                <NutSaoChep noiDung={nh.noi_dung_ck} aria-label="Sao chép nội dung chuyển khoản" /></span>],
            ]} />
            <p className="ghi-chu-qr">Nhà sách sẽ xác nhận ngay sau khi nhận được tiền và chuyển đơn sang trạng thái Đang giao.</p>
          </div>
        </section>
      )}

      <div className="bo-cuc-2-cot">
        <section className="hop-trang" aria-label="Chi tiết sách đã đặt">
          <h2 className="hop-trang__tieu-de">Sách trong đơn hàng ({d.muc.length})</h2>
          <div className="ds-muc-don">{d.muc.map((m) => <MucDon key={m.ma_sach} muc={m} />)}</div>
          <TongTien xem={d} nhanTong="Tổng thanh toán" maGiam={d.ma_giam_gia} />
        </section>
        <aside className="hop-trang" aria-label="Thông tin nhận hàng">
          <h2 className="hop-trang__tieu-de">Thông tin giao hàng</h2>
          <BangThongTin dong={[
            ["Người nhận", d.ho_ten], ["Điện thoại", d.dien_thoai], ["Địa chỉ", d.dia_chi, true],
            d.ghi_chu && ["Ghi chú", d.ghi_chu, true], ["Thanh toán", d.nhan_phuong_thuc], ["Cập nhật lúc", ngay(d.cap_nhat_luc)],
          ]} />
          <Link to="/sach" className="nut nut--chinh nut--rong nut--cach-tren">Tiếp tục mua sách</Link>
          {loiHuy && <p className="thong-bao thong-bao--loi" role="alert">{loiHuy}</p>}
          {d.co_the_huy && <HopHuyDon key={d.cap_nhat_luc} don={d} huy={huy} />}
        </aside>
      </div>
    </>
  );
}

export const Profile = () => <CanDangNhap><HoSo /></CanDangNhap>;
export const MyOrders = () => <CanDangNhap><DonCuaToi /></CanDangNhap>;
export const OrderDetail = () => <CanDangNhap><ChiTietDon /></CanDangNhap>;
export const GuestOrder = () => <ChiTietDon vangLai />;
