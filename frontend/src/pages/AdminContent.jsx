import { useEffect, useRef, useState } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router-dom";
import { api, maNgauNhien, ngay, taiCsvQuanLy, tien } from "../api";
import Cover from "../components/Cover";
import { TrangThaiTai } from "../components/Layout";
import { PhanTrang, Sao, Truong, useTieuDe } from "../components/Storefront";
import useTai from "../useTai";

const base = "/quan-ly";
const NHAN_TT = { cho_thanh_toan: ["Chờ thanh toán", "canh-bao"], dang_giao: ["Đang giao", "thong-tin"], hoan_thanh: ["Hoàn thành", "tot"], da_huy: ["Đã hủy", "loi"] };
const ngayVN = (iso) => (iso ? iso.split("-").reverse().join("/") : "");

export function DauTrang({ tieuDe, moTa, duongDan, children }) {
  useTieuDe(`${tieuDe} — Quản lý Nhà Sách Tri Thức`);
  return (
    <div className="ql-dau-trang">
      <div>
        {duongDan && (
          <nav className="duong-dan duong-dan--ql" aria-label="Đường dẫn">
            <Link to={duongDan[0]}>{duongDan[1]}</Link><span className="duong-dan__ngan" aria-hidden="true">/</span>
            <span className="duong-dan__hien-tai">{duongDan[2]}</span>
          </nav>
        )}
        <h1 className="tieu-de-trang">{tieuDe}</h1>
        {moTa && <p className="phu-de-trang">{moTa}</p>}
      </div>
      {children && <div className="ql-dau-trang__nut">{children}</div>}
    </div>
  );
}

export function Bang({ cot, children }) {
  const cuon = useRef(null);
  // Bảng rộng hơn màn hình (điện thoại): hiện gợi ý "Vuốt ngang" và vệt mờ ở mép còn nội dung, như forms.js cũ.
  useEffect(() => {
    const el = cuon.current;
    const hop = el.parentElement;
    const capNhat = () => {
      const du = el.scrollWidth - el.clientWidth;
      hop.classList.toggle("co-cuon-ngang", du > 4);
      hop.classList.toggle("co-cuon-phai", du - el.scrollLeft > 4);
      hop.classList.toggle("co-cuon-trai", el.scrollLeft > 4);
    };
    capNhat();
    el.addEventListener("scroll", capNhat, { passive: true });
    window.addEventListener("resize", capNhat);
    return () => { el.removeEventListener("scroll", capNhat); window.removeEventListener("resize", capNhat); };
  });
  return (
    <div className="hop-trang hop-bang">
      <div className="goi-y-cuon-bang" aria-hidden="true">Vuốt ngang để xem thêm cột →</div>
      <div className="bang-cuon" ref={cuon}>
      <table className="bang-ql">
        <thead><tr>{cot.map((c) => (Array.isArray(c) ? <th key={c[0]} className={c[1]}>{c[0]}</th> : <th key={c}>{c}</th>))}</tr></thead>
        <tbody>{children}</tbody>
      </table>
    </div></div>
  );
}

export function useLuu() {
  const [loi, setLoi] = useState(null);
  const [loiTruong, setLoiTruong] = useState({});
  const [dangLuu, setDangLuu] = useState(false);
  async function luu(ham) {
    if (dangLuu) return false;
    setDangLuu(true);
    setLoi(null);
    setLoiTruong({});
    try { await ham(); return true; }
    catch (e) { setLoi(e.message); setLoiTruong(e.loiTruong || {}); return false; }
    finally { setDangLuu(false); }
  }
  return { luu, loiTruong, dangLuu, baoLoi: loi && <p className="thong-bao thong-bao--loi" role="alert">{loi}</p> };
}

function DuLieu({ duongDan, children }) {
  const { duLieu, dangTai, loi, taiLai } = useTai(() => api.quanLy(duongDan), [duongDan]);
  return <TrangThaiTai dangTai={dangTai && !duLieu} loi={loi}>{duLieu && children(duLieu, taiLai)}</TrangThaiTai>;
}

const TrangTrong = ({ tieuDe, moTa, children }) => (
  <div className="trang-thai-trong">
    <h2 className="trang-thai-trong__tieu-de">{tieuDe}</h2>
    {moTa && <p className="trang-thai-trong__mo-ta">{moTa}</p>}
    {children}
  </div>
);

// Ô sách trong bảng quản lý: bìa nhỏ + tên + dòng phụ.
const OSach = ({ sach, link, phu }) => (
  <div className="o-sach-ql">
    <div className="o-sach-ql__bia">{link ? <Link to={link} aria-label={sach.tieu_de}><Cover sach={sach} nho /></Link> : <Cover sach={sach} nho />}</div>
    <div className="o-sach-ql__chu">
      {link ? <Link to={link} className="o-sach-ql__ten">{sach.tieu_de}</Link> : <span className="o-sach-ql__ten">{sach.tieu_de}</span>}
      <div className="o-sach-ql__phu">{phu}</div>
    </div>
  </div>
);

// ---------------- Tổng quan ----------------

const nhanTien = (v) => (v >= 1000000 ? `${(v / 1000000).toFixed(1)}tr` : `${Math.trunc(v / 1000)}k`);

// Biểu đồ cột SVG như dashboard cũ: lưới 0/50/100%, cột cuối (hôm nay / tháng này) màu nhấn.
function BieuDoCot({ ds, nhanCot, nhanTruc, moiNhan, hienSo, padT, tile, chuThich }) {
  const max = Math.max(...ds.map((d) => d.tien), 0);
  const chia = max || 1;
  const [W, H, L, R, B] = [680, 248, 84, 18, 38];
  const wPlot = W - L - R;
  const hPlot = H - padT - B;
  const buoc = wPlot / ds.length;
  const rong = buoc > (tile > 0.6 ? 6 : 12) ? buoc * tile : tile > 0.6 ? 4 : 10;
  const tong = ds.reduce((t, d) => t + d.tien, 0);
  return (
    <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`${chuThich}. Tổng ${tien(tong)}, cao nhất ${tien(max)}.`}>
      {[0, 0.5, 1].map((p) => {
        const y = padT + hPlot - hPlot * p;
        return (
          <g key={p}>
            <line x1={L} y1={y} x2={W - R} y2={y} stroke="#e6e7ec" strokeWidth="1" strokeDasharray={p > 0 ? "4 4" : undefined} />
            <text x={L - 8} y={y + 4.5} textAnchor="end" fill="#626875" fontSize="13.5">{nhanTruc(Math.trunc(max * p))}</text>
          </g>
        );
      })}
      {ds.map((d, i) => {
        const cao = (d.tien / chia) * hPlot;
        const caoVe = cao >= (hienSo ? 3 : 2) ? cao : d.tien > 0 ? (hienSo ? 3 : 2) : 0;
        const x = L + i * buoc + (buoc - rong) / 2;
        const y = padT + hPlot - caoVe;
        const cuoi = i === ds.length - 1;
        return (
          <g key={i}>
            <title>{`${d.nhan}: ${tien(d.tien)}`}</title>
            <rect x={x} y={y} width={rong} height={caoVe} rx={hienSo ? 4 : 3} fill={cuoi ? "#c92127" : "#6e7787"} fillOpacity={cuoi ? 1 : 0.85} />
            {hienSo && d.tien > 0 && <text x={x + rong / 2} y={y - 6} textAnchor="middle" fill="#525866" fontSize="13.5" fontWeight="600">{nhanTien(d.tien)}</text>}
            {(moiNhan(i) || cuoi) && <text x={x + rong / 2} y={H - 10} textAnchor="middle" fill="#525866" fontSize="13.5">{nhanCot(d)}</text>}
          </g>
        );
      })}
    </svg>
  );
}

function HopBieuDo({ tieuDe, nhan, ds, cotBang, goiYCuon, children }) {
  const tong = ds.reduce((t, d) => t + d.tien, 0);
  return (
    <div className="hop-trang hop-bieu-do">
      <div className="hop-bieu-do__dau">
        <div>
          <h2 className="hop-trang__tieu-de hop-trang__tieu-de--sat">{tieuDe}</h2>
          <p className="phu-de-trang phu-de-trang--nho">Tổng {tieuDe.includes("30") ? "30 ngày" : "12 tháng"}: <strong>{tien(tong)}</strong></p>
        </div>
        <span className="nhan nhan--trung-tinh">{nhan}</span>
      </div>
      {ds.length ? (
        <>
          <div className="boc-bieu-do"><div className="khung-svg-bieu-do">{children}</div></div>
          <p className="goi-y-cuon-bieu-do">{goiYCuon}</p>
          <details className="bang-so-lieu-bieu-do">
            <summary>Bảng số liệu {tieuDe.toLowerCase()}</summary>
            <div className="bang-so-lieu-bieu-do__cuon">
              <table>
                <thead><tr><th scope="col">{cotBang}</th><th scope="col">Doanh thu</th></tr></thead>
                <tbody>{ds.map((d) => <tr key={d.nhan}><td>{d.nhan}</td><td>{tien(d.tien)}</td></tr>)}</tbody>
              </table>
            </div>
          </details>
        </>
      ) : <div className="trang-thai-trong">Chưa có dữ liệu doanh thu.</div>}
    </div>
  );
}

function TongQuan({ ds }) {
  const { luu, baoLoi } = useLuu();
  const ngay30 = ds.doanh_thu_ngay.map((d) => ({ nhan: d.ngay, tien: d.tien }));
  const thang12 = ds.doanh_thu_thang.map((d) => ({ nhan: d.thang, tien: d.tien }));
  const maxBan = Math.max(...ds.ban_chay.map((x) => x.so_ban), 1);
  const choTT = ds.don_cho_thanh_toan;
  return <>
    <DauTrang tieuDe="Tổng quan cửa hàng" moTa="Theo dõi doanh thu hoàn thành (tạm tính trừ giảm giá), tình hình đơn hàng và tồn kho.">
      <button type="button" className="nut nut--phu nut--nho" onClick={() => luu(() => taiCsvQuanLy("don.csv"))}>Xuất đơn CSV</button>
      <button type="button" className="nut nut--phu nut--nho" onClick={() => luu(() => taiCsvQuanLy("doanh-thu.csv"))}>Xuất doanh thu CSV</button>
      <Link to={`${base}/sach/moi`} className="nut nut--chinh nut--nho">+ Thêm sách</Link>
    </DauTrang>
    {baoLoi}
    <section className="luoi-the-so" aria-label="Chỉ số tổng quan">
      <article className="the-so the-so--nhan">
        <div className="the-so__nhan">Doanh thu tháng này</div>
        <div className="the-so__gia-tri">{tien(ds.the.doanh_thu_thang)}</div>
        <div className="the-so__phu">Chỉ tính đơn đã hoàn thành</div>
      </article>
      <Link to={`${base}/don?trang_thai=cho_thanh_toan`} className={`the-so${choTT > 0 ? " the-so--canh-bao" : ""}`}>
        <div className="the-so__nhan">Chờ thanh toán chuyển khoản</div>
        <div className="the-so__gia-tri">{choTT}</div>
        <div className="the-so__phu">Đơn chuyển khoản chưa xác nhận tiền →</div>
      </Link>
      <Link to={`${base}/sach?loc=sap_het`} className={`the-so${ds.the.sach_sap_het > 0 ? " the-so--canh-bao" : ""}`}>
        <div className="the-so__nhan">Sách sắp hết hàng</div>
        <div className="the-so__gia-tri">{ds.the.sach_sap_het}</div>
        <div className="the-so__phu">Tồn kho từ 5 cuốn trở xuống</div>
      </Link>
      <Link to={`${base}/khach-hang`} className="the-so">
        <div className="the-so__nhan">Khách hàng đăng ký</div>
        <div className="the-so__gia-tri">{ds.the.so_khach}</div>
        <div className="the-so__phu">Xem danh sách khách hàng →</div>
      </Link>
    </section>
    <section className="luoi-bieu-do" aria-label="Biểu đồ doanh thu">
      <HopBieuDo tieuDe="Doanh thu 30 ngày gần nhất" nhan="Theo ngày" ds={ngay30} cotBang="Ngày" goiYCuon="Đang hiện ngày mới nhất • Vuốt ngang để xem các ngày trước.">
        <BieuDoCot ds={ngay30} padT={20} tile={0.66} chuThich="Biểu đồ cột doanh thu 30 ngày gần nhất"
          nhanTruc={(v) => `${Math.trunc(v / 1000)}k`} moiNhan={(i) => i % 5 === 0} nhanCot={(d) => `${d.nhan.slice(8, 10)}/${d.nhan.slice(5, 7)}`} />
      </HopBieuDo>
      <HopBieuDo tieuDe="Doanh thu 12 tháng" nhan="Theo tháng" ds={thang12} cotBang="Tháng" goiYCuon="Đang hiện tháng gần nhất • Vuốt ngang để xem các tháng trước.">
        <BieuDoCot ds={thang12} padT={28} tile={0.56} hienSo chuThich="Biểu đồ cột doanh thu 12 tháng"
          nhanTruc={nhanTien} moiNhan={() => true} nhanCot={(d) => `${d.nhan.slice(5, 7)}/${d.nhan.slice(2, 4)}`} />
      </HopBieuDo>
    </section>
    <section className="luoi-ql-2-cot" aria-label="Bán chạy và cảnh báo tồn kho">
      <div className="hop-trang">
        <div className="dau-muc dau-muc--gon">
          <h2 className="hop-trang__tieu-de">Top 10 sách bán chạy</h2>
          <Link to={`${base}/sach`} className="hop-loc__xoa">Quản lý sách →</Link>
        </div>
        {ds.ban_chay.length ? (
          <div className="ds-top-ql">
            {ds.ban_chay.map(({ sach, so_ban }, i) => (
              <div className="muc-top-ql" key={sach.ma}>
                <span className={`muc-top-ql__hang${i < 3 ? " muc-top-ql__hang--noi" : ""}`}>{i + 1}</span>
                <div className="muc-top-ql__bia"><Cover sach={sach} nho /></div>
                <div className="muc-top-ql__thong-tin">
                  <Link to={`${base}/sach/${sach.ma}/sua`} className="muc-top-ql__ten">{sach.tieu_de}</Link>
                  <div className="muc-top-ql__phu">{sach.tac_gia} • {tien(sach.gia)}</div>
                  <div className="thanh-tien-do-nho" aria-hidden="true"><span style={{ width: `${Math.trunc((so_ban * 100) / maxBan)}%` }} /></div>
                </div>
                <div className="muc-top-ql__so">{so_ban} cuốn</div>
              </div>
            ))}
          </div>
        ) : <div className="trang-thai-trong">Chưa có thống kê sách bán chạy.</div>}
      </div>
      <div className="hop-trang">
        <div className="dau-muc dau-muc--gon">
          <h2 className="hop-trang__tieu-de">Cảnh báo sắp hết hàng (tồn ≤ 5)</h2>
          <span className={`nhan ${ds.sap_het.length ? "nhan--canh-bao" : "nhan--tot"}`}>{ds.sap_het.length} đầu sách</span>
        </div>
        {ds.sap_het.length ? (
          <div className="ds-sap-het">
            {ds.sap_het.map((s) => (
              <div className="muc-sap-het" key={s.ma}>
                <div className="muc-sap-het__thong-tin">
                  <Link to={`${base}/sach/${s.ma}/sua`} className="muc-top-ql__ten">{s.tieu_de}</Link>
                  <div className="muc-top-ql__phu">{s.tac_gia} • {tien(s.gia)}</div>
                </div>
                <div className="muc-sap-het__phai">
                  {s.ton_kho <= 0 ? <span className="nhan nhan--loi">Hết hàng (0)</span> : <span className="nhan nhan--canh-bao">Còn {s.ton_kho}</span>}
                  <Link to={`${base}/sach/${s.ma}/sua`} className="nut nut--phu nut--nho">Cập nhật</Link>
                </div>
              </div>
            ))}
          </div>
        ) : <div className="trang-thai-trong">Tất cả đầu sách hiện đều còn đủ tồn kho.</div>}
      </div>
    </section>
  </>;
}

// ---------------- Sách ----------------

function SachQuanLy() {
  const [thamSo, setThamSo] = useSearchParams();
  const loc = { q: thamSo.get("q") || "", danh_muc: thamSo.get("danh_muc") || "", loc: thamSo.get("loc") || "", trang: thamSo.get("trang") || "1" };
  const kq = useTai(() => api.quanLy(`sach?${new URLSearchParams(loc)}`), [thamSo.toString()]);
  const { luu, baoLoi } = useLuu();
  const datLoc = (moi) => setThamSo(Object.fromEntries(Object.entries({ ...loc, ...moi }).filter(([k, v]) => v && !(k === "trang" && v === "1"))));
  const coLoc = loc.q || loc.danh_muc || loc.loc;
  return (
    <>
      <DauTrang tieuDe="Quản lý sách" moTa={kq.duLieu && <>Tổng cộng <strong>{kq.duLieu.tong}</strong> đầu sách trong kết quả hiện tại.</>}>
        <Link className="nut nut--chinh" to={`${base}/sach/moi`}>+ Thêm sách mới</Link>
      </DauTrang>
      <form key={thamSo.toString()} className="ql-thanh-loc" onSubmit={(e) => { e.preventDefault(); datLoc({ ...Object.fromEntries(new FormData(e.currentTarget)), trang: "1" }); }}>
        <div className="ql-thanh-loc__o-tim">
          <label className="sr-only" htmlFor="ql-q">Tìm sách</label>
          <input id="ql-q" name="q" type="search" className="o-nhap" placeholder="Tìm theo tên sách, tác giả, nhà xuất bản..." defaultValue={loc.q} />
        </div>
        <div className="ql-thanh-loc__chon">
          <label className="sr-only" htmlFor="ql-dm">Thể loại</label>
          <select id="ql-dm" name="danh_muc" className="o-chon" defaultValue={loc.danh_muc}>
            <option value="">Tất cả thể loại</option>
            {kq.duLieu?.danh_muc.map((d) => <option key={d.ma} value={d.duong_dan}>{d.ten}</option>)}
          </select>
        </div>
        <div className="ql-thanh-loc__chon">
          <label className="sr-only" htmlFor="ql-loc">Trạng thái bán &amp; tồn kho</label>
          <select id="ql-loc" name="loc" className="o-chon" defaultValue={loc.loc}>
            <option value="">Tất cả trạng thái</option><option value="sap_het">Sắp hết hàng (tồn ≤ 5)</option><option value="ngung_ban">Đang ngừng bán</option>
          </select>
        </div>
        <div className="ql-thanh-loc__nut">
          <button type="submit" className="nut nut--chinh">Lọc</button>
          {coLoc && <Link to={`${base}/sach`} className="nut nut--phu">Xóa lọc</Link>}
        </div>
      </form>
      {baoLoi}
      <TrangThaiTai dangTai={kq.dangTai && !kq.duLieu} loi={kq.loi}>
        {kq.duLieu && (kq.duLieu.muc.length ? (
          <>
            <Bang cot={["Sách", "Giá bán", "Tồn kho", "Trạng thái", ["Thao tác", "cot-phai"]]}>
              {kq.duLieu.muc.map((s) => <tr key={s.ma}>
                <td><OSach sach={s} link={`${base}/sach/${s.ma}/sua`} phu={`${s.tac_gia}${s.nha_xuat_ban ? ` • ${s.nha_xuat_ban}` : ""}`} /></td>
                <td className="o-gia-ql">
                  <strong className="chu-nhan">{tien(s.gia)}</strong>
                  {s.gia_bia > s.gia && <div className="o-gia-ql__bia">{tien(s.gia_bia)}</div>}
                </td>
                <td>{s.ton_kho <= 0 ? <span className="nhan nhan--loi">0 • Hết</span>
                  : s.ton_kho <= 5 ? <span className="nhan nhan--canh-bao">{s.ton_kho} • Sắp hết</span>
                    : <span className="nhan nhan--tot">{s.ton_kho} cuốn</span>}</td>
                <td>{s.dang_ban ? <span className="nhan nhan--tot">Đang bán</span> : <span className="nhan nhan--trung-tinh">Ngừng bán</span>}</td>
                <td className="cot-phai"><div className="cum-thao-tac-bang">
                  <Link className="nut nut--phu nut--nho" to={`${base}/sach/${s.ma}/sua`}>Sửa</Link>
                  <button type="button" className={`nut nut--nhe nut--nho ${s.dang_ban ? "chu-loi" : "chu-tot"}`} onClick={() => {
                    if (s.dang_ban && !window.confirm(`Ngừng bán cuốn «${s.tieu_de}»? Sách sẽ tạm ẩn khỏi cửa hàng.`)) return;
                    luu(async () => { await api.quanLy(`sach/${s.ma}/ban`, { method: "PATCH", body: { dang_ban: !s.dang_ban } }); kq.taiLai(); });
                  }}>{s.dang_ban ? "Ngừng bán" : "Mở bán lại"}</button>
                </div></td>
              </tr>)}
            </Bang>
            <PhanTrang trang={kq.duLieu.trang} soTrang={kq.duLieu.so_trang} nhan="Phân trang sách" chon={(so) => datLoc({ trang: String(so) })} />
          </>
        ) : (
          <TrangTrong tieuDe="Không tìm thấy sách nào" moTa="Thử đổi từ khóa hoặc bộ lọc.">
            {coLoc && <Link to={`${base}/sach`} className="nut nut--phu">Xóa lọc</Link>}
          </TrangTrong>
        ))}
      </TrangThaiTai>
    </>
  );
}

function FormSach({ sach, danhMuc }) {
  const { luu, loiTruong, baoLoi, dangLuu } = useLuu();
  const nav = useNavigate();
  const [maThaoTac] = useState(maNgauNhien);
  const [mau, setMau] = useState(sach?.mau_bia || "#334455");
  const o = (name, nhan, props = {}) => <Truong name={name} nhan={nhan} defaultValue={sach?.[name] ?? props.defaultValue ?? ""} loi={loiTruong[name]} {...props} />;
  return (
    <>
      <DauTrang tieuDe={sach ? `Sửa sách #${sach.ma}` : "Thêm sách mới"} duongDan={[`${base}/sach`, "Quản lý sách", sach ? "Chỉnh sửa" : "Thêm sách mới"]}>
        <Link className="nut nut--phu" to={`${base}/sach`}>← Danh sách sách</Link>
      </DauTrang>
      <form className="bo-cuc-sua-sach" onSubmit={(e) => {
        e.preventDefault();
        const form = new FormData(e.currentTarget);
        luu(async () => {
          await api.quanLy(sach ? `sach/${sach.ma}` : "sach", { method: sach ? "PUT" : "POST", body: form });
          nav(`${base}/sach`);
        });
      }}>
        <input type="hidden" name="ma_thao_tac" value={maThaoTac} />
        <input type="hidden" name="ton_kho_goc" value={sach?.ton_kho ?? 0} />
        <div className="hop-trang">
          <h2 className="hop-trang__tieu-de">Thông tin đầu sách</h2>
          {o("tieu_de", "Tiêu đề sách", { required: true, maxLength: 255, placeholder: "Nhập tên sách..." })}
          <div className="luoi-form-2">
            {o("tac_gia", "Tác giả", { required: true, maxLength: 255, placeholder: "Tên tác giả" })}
            <div className="truong">
              <label className="truong__nhan" htmlFor="s-dm">Thể loại <span className="truong__bat-buoc">*</span></label>
              <select id="s-dm" name="ma_danh_muc" className={`o-chon${loiTruong.ma_danh_muc ? " o-chon--loi" : ""}`} defaultValue={sach?.ma_danh_muc || ""} required>
                <option value="">— Chọn thể loại —</option>
                {danhMuc.map(({ danh_muc: d }) => <option key={d.ma} value={d.ma}>{d.ten}</option>)}
              </select>
              {loiTruong.ma_danh_muc && <p className="truong__loi" role="alert">{loiTruong.ma_danh_muc}</p>}
            </div>
          </div>
          <div className="luoi-form-3">
            {o("nha_xuat_ban", "Nhà xuất bản", { maxLength: 255, placeholder: "NXB Trẻ, Kim Đồng..." })}
            {o("nam_xuat_ban", "Năm xuất bản", { type: "number", min: 1900, max: 2100, placeholder: "2026" })}
            {o("so_trang", "Số trang", { type: "number", min: 1, placeholder: "320" })}
          </div>
          <div className="luoi-form-3">
            {o("gia", "Giá bán (đ)", { type: "number", min: 0, required: true, placeholder: "85000" })}
            {o("gia_bia", "Giá bìa (đ)", { type: "number", min: 0, required: true, placeholder: "100000", goiY: "Phải lớn hơn hoặc bằng giá bán." })}
            {o("ton_kho", "Tồn kho", { type: "number", min: 0, required: true, goiY: sach && `Tồn gốc lúc mở form: ${sach.ton_kho} (cập nhật theo chênh lệch).` })}
          </div>
          {o("mo_ta", "Giới thiệu nội dung", { nhieuDong: true, rows: 4, maxLength: 20000, placeholder: "Tóm tắt nội dung nổi bật của cuốn sách..." })}
          <label className="hop-kiem-ql">
            <input type="checkbox" name="dang_ban" value="1" defaultChecked={sach?.dang_ban ?? true} />
            <span><strong>Đang mở bán</strong> trên cửa hàng (bỏ chọn để tạm ẩn khỏi khách)</span>
          </label>
          {baoLoi}
          <div className="cum-nut-form">
            <button type="submit" className="nut nut--chinh nut--lon" disabled={dangLuu}>{dangLuu ? "Đang lưu…" : sach ? "Lưu thay đổi" : "Tạo sách mới"}</button>
            <Link to={`${base}/sach`} className="nut nut--phu nut--lon">Hủy</Link>
          </div>
        </div>
        <aside className="hop-trang">
          <h2 className="hop-trang__tieu-de">Ảnh bìa sách</h2>
          <div className="xem-truoc-bia-ql">
            {sach ? (
              <>
                <div className="xem-truoc-bia-ql__bia"><Cover sach={{ ...sach, mau_bia: mau }} /></div>
                <p className="truong__goi-y canh-giua">{sach.anh_bia ? `Đang dùng ảnh tải lên (${sach.anh_bia})` : "Đang dùng bìa minh họa SVG tự vẽ"}</p>
              </>
            ) : (
              <div className="trang-thai-trong">
                <p className="trang-thai-trong__tieu-de">Chưa có ảnh tải lên</p>
                <p className="trang-thai-trong__mo-ta">Nếu để trống ảnh bìa, hệ thống sẽ tự vẽ bìa SVG theo màu bên dưới.</p>
              </div>
            )}
          </div>
          <Truong nhan="Tải ảnh bìa mới" name="anh_bia" type="file" accept="image/png,image/jpeg,image/webp" goiY="Định dạng hỗ trợ: PNG, JPEG hoặc WebP (khuyến nghị tỉ lệ dọc 2:3)." />
          <div className="truong">
            <label className="truong__nhan" htmlFor="s-mau">Màu bìa tự vẽ (SVG)</label>
            <div className="chon-mau-ql">
              <input id="s-mau" type="color" name="mau_bia" value={mau} onChange={(e) => setMau(e.target.value)} />
              <span className="truong__goi-y">Mã màu hiện tại: <code>{mau}</code></span>
            </div>
            {loiTruong.mau_bia && <p className="truong__loi" role="alert">{loiTruong.mau_bia}</p>}
          </div>
        </aside>
      </form>
    </>
  );
}

function SuaSach() {
  const { ma } = useParams();
  return <DuLieu duongDan="danh-muc">{(ds) => (ma
    ? <DuLieu duongDan={`sach/${ma}`}>{(sach) => <FormSach key={ma} sach={sach} danhMuc={ds} />}</DuLieu>
    : <FormSach danhMuc={ds} />)}</DuLieu>;
}

// ---------------- Thể loại ----------------

function DongDanhMuc({ muc, luu, taiLai, dangLuu }) {
  const d = muc.danh_muc;
  const id = `sua-dm-${d.ma}`;
  return (
    <tr>
      <td colSpan={3}>
        <form id={id} className="form-sua-dm-dong" onSubmit={(e) => {
          e.preventDefault();
          const body = Object.fromEntries(new FormData(e.currentTarget));
          luu(async () => { await api.quanLy(`danh-muc/${d.ma}`, { method: "PUT", body }); taiLai(); });
        }}>
          <input className="o-nhap o-nhap--nho" name="ten" defaultValue={d.ten} required maxLength={100} aria-label={`Tên thể loại ${d.ten}`} />
          <input className="o-nhap o-nhap--nho chu-ma" name="duong_dan" defaultValue={d.duong_dan} required maxLength={100} aria-label={`Đường dẫn ${d.ten}`} />
          <input className="o-nhap o-nhap--nho" name="thu_tu" type="number" min="0" defaultValue={d.thu_tu} aria-label={`Thứ tự ${d.ten}`} />
        </form>
      </td>
      <td>
        <span className={`nhan ${muc.so_sach > 0 ? "nhan--thong-tin" : "nhan--trung-tinh"}`}>{muc.so_sach} đầu sách</span>
        {muc.so_sach > muc.so_sach_dang_ban && <div className="truong__goi-y">{muc.so_sach_dang_ban} đang bán • {muc.so_sach - muc.so_sach_dang_ban} ngừng bán</div>}
      </td>
      <td className="cot-phai"><div className="cum-thao-tac-bang">
        <button type="submit" form={id} className="nut nut--phu nut--nho" disabled={dangLuu}>Lưu</button>
        {muc.so_sach === 0 ? (
          <button type="button" className="nut nut--nhe nut--nho chu-loi" disabled={dangLuu} onClick={() => {
            if (window.confirm(`Xóa thể loại ${d.ten}?`)) luu(async () => { await api.quanLy(`danh-muc/${d.ma}`, { method: "DELETE" }); taiLai(); });
          }}>Xóa</button>
        ) : <span className="truong__goi-y ghi-chu-dong">{muc.so_sach_dang_ban === 0 ? "Còn sách ngừng bán" : "Đang có sách"}</span>}
      </div></td>
    </tr>
  );
}

function DanhMuc({ ds, taiLai }) {
  const { luu, baoLoi, loiTruong, dangLuu } = useLuu();
  return (
    <>
      <DauTrang tieuDe="Quản lý thể loại" moTa="Thêm, chỉnh sửa tên / đường dẫn / thứ tự hiển thị. Chỉ xóa được thể loại khi không còn sách." />
      <section className="hop-trang hop-trang--cach-duoi" aria-labelledby="tieu-de-them-dm">
        <h2 id="tieu-de-them-dm" className="hop-trang__tieu-de">Thêm thể loại mới</h2>
        <form className="form-luoi-ngang" onSubmit={(e) => {
          e.preventDefault();
          const form = e.currentTarget;
          const body = Object.fromEntries(new FormData(form));
          luu(async () => { await api.quanLy("danh-muc", { method: "POST", body }); form.reset(); taiLai(); });
        }}>
          <Truong nhan="Tên thể loại" name="ten" required maxLength={100} placeholder="Ví dụ: Tâm lý học" loi={loiTruong.ten} />
          <Truong nhan="Đường dẫn (slug)" name="duong_dan" required maxLength={100} placeholder="tam-ly-hoc" loi={loiTruong.duong_dan} />
          <Truong nhan="Thứ tự" name="thu_tu" type="number" min="0" defaultValue={ds.length + 1} />
          <div className="form-luoi-ngang__nut"><button type="submit" className="nut nut--chinh nut--rong" disabled={dangLuu}>+ Thêm thể loại</button></div>
        </form>
      </section>
      {baoLoi}
      {ds.length ? (
        <Bang cot={["Tên thể loại", "Đường dẫn (slug)", "Thứ tự", "Số sách", ["Thao tác", "cot-phai"]]}>
          {ds.map((muc) => <DongDanhMuc key={`${muc.danh_muc.ma}-${muc.danh_muc.ten}-${muc.danh_muc.duong_dan}-${muc.danh_muc.thu_tu}`} {...{ muc, luu, taiLai, dangLuu }} />)}
        </Bang>
      ) : <TrangTrong tieuDe="Chưa có thể loại nào." />}
    </>
  );
}

// ---------------- Mã giảm giá ----------------

function MaGiamGia({ ds, taiLai }) {
  const { luu, baoLoi, dangLuu } = useLuu();
  return (
    <>
      <DauTrang tieuDe="Quản lý mã giảm giá" moTa="Tạo chương trình khuyến mãi mới và bật/tắt mã giảm giá bất cứ lúc nào." />
      <section className="hop-trang hop-trang--cach-duoi" aria-labelledby="tieu-de-tao-mgg">
        <h2 id="tieu-de-tao-mgg" className="hop-trang__tieu-de">Tạo mã giảm giá mới</h2>
        <form onSubmit={(e) => {
          e.preventDefault();
          const form = e.currentTarget;
          const body = Object.fromEntries(new FormData(form));
          luu(async () => { await api.quanLy("ma-giam-gia", { method: "POST", body }); form.reset(); taiLai(); });
        }}>
          <div className="luoi-form-3">
            <Truong nhan="Mã giảm giá (chữ in hoa)" name="ma" required maxLength={32} placeholder="GIAM20K" className="o-nhap o-nhap--ma" />
            <div className="truong">
              <label className="truong__nhan" htmlFor="mgg-kieu">Kiểu giảm <span className="truong__bat-buoc">*</span></label>
              <select id="mgg-kieu" className="o-chon" name="kieu" required>
                <option value="phan_tram">Theo phần trăm (%)</option><option value="tien">Trừ số tiền cố định (đ)</option>
              </select>
            </div>
            <Truong nhan="Giá trị giảm" name="gia_tri" type="number" min="1" required placeholder="10 hoặc 30000" />
          </div>
          <div className="luoi-form-3">
            <Truong nhan="Đơn tối thiểu (đ)" name="don_toi_thieu" type="number" min="0" defaultValue="0" placeholder="100000" />
            <Truong nhan="Ngày hết hạn (có thể trống)" name="het_han" type="date" />
            <Truong nhan="Số lượt tối đa (có thể trống)" name="so_luot_toi_da" type="number" min="1" placeholder="Không giới hạn" />
          </div>
          {baoLoi}
          <button type="submit" className="nut nut--chinh" disabled={dangLuu}>+ Tạo mã giảm giá</button>
        </form>
      </section>
      {ds.length ? (
        <Bang cot={["Mã", "Mức giảm", "Đơn tối thiểu", "Lượt dùng", "Hết hạn", "Trạng thái", ["Thao tác", "cot-phai"]]}>
          {ds.map((m) => <tr key={m.ma}>
            <td className="chu-ma chu-nhan chu-dam">{m.ma}</td>
            <td className="chu-dam khong-xuong-dong">{m.kieu === "phan_tram" ? `Giảm ${m.gia_tri}%` : `Giảm ${tien(m.gia_tri)}`}</td>
            <td className="khong-xuong-dong">{tien(m.don_toi_thieu)}</td>
            <td className="khong-xuong-dong">{m.da_dung} / {m.so_luot_toi_da ?? "∞"}</td>
            <td className="khong-xuong-dong chu-phu">{m.het_han ? ngayVN(m.het_han) : "Không giới hạn"}</td>
            <td>{m.dang_bat ? <span className="nhan nhan--tot">Đang bật</span> : <span className="nhan nhan--trung-tinh">Đang tắt</span>}</td>
            <td className="cot-phai"><button type="button" className="nut nut--phu nut--nho" disabled={dangLuu} onClick={() => luu(async () => {
              await api.quanLy(`ma-giam-gia/${encodeURIComponent(m.ma)}`, { method: "PATCH", body: {} }); taiLai();
            })}>{m.dang_bat ? "Tắt mã" : "Bật lại"}</button></td>
          </tr>)}
        </Bang>
      ) : <TrangTrong tieuDe="Chưa có mã giảm giá nào" moTa="Tạo mã đầu tiên bằng biểu mẫu phía trên." />}
    </>
  );
}

// ---------------- Đánh giá & khách hàng ----------------

function DanhGia({ ds, taiLai }) {
  const { luu, baoLoi, dangLuu } = useLuu();
  return <>
    <DauTrang tieuDe="Quản lý đánh giá độc giả" moTa="Kiểm duyệt nhận xét của khách hàng — ẩn hoặc hiện lại ngay trên trang chi tiết sách." />
    {baoLoi}
    {ds.length ? (
      <div className="ds-danh-gia">
        {ds.map(({ danh_gia: d, sach, khach }) => (
          <article key={d.ma} className={`hop-trang the-dg-ql${d.an ? " the-dg-an" : ""}`}>
            <div className="muc-danh-gia__dau">
              <div>
                <div className="the-dg-ql__dong">
                  <Link to={`/sach/${sach.ma}`} className="chu-dam">{sach.tieu_de}</Link>
                  {d.an ? <span className="nhan nhan--loi">Đang ẩn</span> : <span className="nhan nhan--tot">Đang hiện</span>}
                </div>
                <div className="the-dg-ql__phu">
                  <span><strong>{khach.ho_ten}</strong> ({khach.email})</span><span>•</span>
                  <Sao diem={d.so_sao} /><span>•</span><span>{ngay(d.tao_luc)}</span>
                </div>
              </div>
              <button type="button" className={`nut nut--phu nut--nho${d.an ? "" : " chu-loi"}`} disabled={dangLuu} onClick={() => luu(async () => {
                await api.quanLy(`danh-gia/${d.ma}`, { method: "PATCH", body: {} }); taiLai();
              })}>{d.an ? "Hiện lại" : "Ẩn đánh giá"}</button>
            </div>
            <p className="muc-danh-gia__noi-dung">{d.noi_dung}</p>
          </article>
        ))}
      </div>
    ) : <TrangTrong tieuDe="Chưa có đánh giá nào" moTa="Đánh giá của khách hàng sau khi mua sách sẽ xuất hiện tại đây." />}
  </>;
}

function KhachHang({ ds }) {
  return <>
    <DauTrang tieuDe="Danh sách khách hàng" moTa={<>Tổng <strong>{ds.length}</strong> tài khoản khách hàng đã đăng ký.</>} />
    {ds.length ? (
      <Bang cot={["Khách hàng", "Liên hệ", "Ngày tạo", ["Số đơn", "cot-phai"], ["Tổng chi tiêu", "cot-phai"]]}>
        {ds.map(({ khach: k, so_don, tong_chi }) => <tr key={k.ma}>
          <td><div className="o-khach-ql"><span className="muc-danh-gia__avt" aria-hidden="true">{k.ho_ten.slice(0, 1).toUpperCase()}</span><span className="chu-dam">{k.ho_ten}</span></div></td>
          <td><div>{k.email}</div>{k.dien_thoai && <div className="chu-phu chu-nho">{k.dien_thoai}</div>}</td>
          <td className="khong-xuong-dong chu-phu">{ngay(k.ngay_tao)}</td>
          <td className="cot-phai chu-dam">{so_don}</td>
          <td className="cot-phai chu-dam chu-nhan khong-xuong-dong">{tien(tong_chi)}</td>
        </tr>)}
      </Bang>
    ) : <TrangTrong tieuDe="Chưa có khách hàng đăng ký" moTa="Khách hàng tạo tài khoản sẽ hiển thị kèm thống kê đơn hàng tại đây." />}
  </>;
}

// ---------------- Review ----------------

const TT_REVIEW = [["", "Tất cả"], ["nhap", "Nháp"], ["da_duyet", "Đã duyệt"]];
const NhanReview = ({ tt }) => (tt === "da_duyet" ? <span className="nhan nhan--tot">Đã duyệt</span> : <span className="nhan nhan--canh-bao">Nháp</span>);
const sachCuaReview = (r) => ({ ma: r.ma_sach, tieu_de: r.sach?.tieu_de || `Sách #${r.ma_sach}`, tac_gia: r.sach?.tac_gia, anh_bia: r.sach?.anh_bia });

function Review() {
  const [thamSo, setThamSo] = useSearchParams();
  const loc = thamSo.get("trang_thai") || "";
  const { luu, baoLoi, dangLuu } = useLuu();
  return (
    <DuLieu duongDan={`review${loc ? `?trang_thai=${loc}` : ""}`}>{(ds, taiLai) => <>
      <DauTrang tieuDe="Review của nhà sách" moTa={<>Biên tập và phê duyệt bài giới thiệu sách chính thức trước khi hiển thị công khai trên trang chi tiết sách. Hiện có <strong>{ds.bai_review.length}</strong> bài trong bộ lọc này.</>}>
        <Link className="nut nut--chinh" to={`${base}/review/moi`}>+ Viết review</Link>
      </DauTrang>
      <div className="cum-sap-xep tieu-de-co-khoang" role="group" aria-label="Lọc trạng thái review">
        {TT_REVIEW.map(([g, n]) => <button key={g} type="button" className={`nut-sap-xep${loc === g ? " nut-sap-xep--chon" : ""}`}
          aria-current={loc === g ? "page" : undefined} onClick={() => setThamSo(g ? { trang_thai: g } : {})}>{n}</button>)}
      </div>
      {baoLoi}
      {ds.bai_review.length ? (
        <Bang cot={["Sách", "Tiêu đề review", "Trạng thái", ["Thao tác", "cot-phai"]]}>
          {ds.bai_review.map((r) => <tr key={r.ma}>
            <td><OSach sach={sachCuaReview(r)} link={`/sach/${r.ma_sach}`} phu={`${r.sach?.tac_gia ? `${r.sach.tac_gia} • ` : ""}Mã sách #${r.ma_sach}`} /></td>
            <td><div className="ql-review-tieu-de">
              <Link to={`${base}/review/${r.ma}/sua`} className="o-sach-ql__ten">{r.tieu_de}</Link>
              <div className="o-sach-ql__phu">{r.tac_gia_review} • Tạo lúc {ngay(r.tao_luc)}{r.duyet_luc && ` • Duyệt lúc ${ngay(r.duyet_luc)}`}</div>
            </div></td>
            <td className="khong-xuong-dong"><NhanReview tt={r.trang_thai} /></td>
            <td className="cot-phai"><div className="cum-thao-tac-bang">
              <Link className="nut nut--phu nut--nho" to={`${base}/review/${r.ma}/sua`}>Sửa</Link>
              <button type="button" className={`nut nut--nho ${r.trang_thai === "da_duyet" ? "nut--nhe chu-loi" : "nut--chinh"}`} disabled={dangLuu}
                onClick={() => luu(async () => { await api.quanLy(`review/${r.ma}`, { method: "PATCH", body: { duyet: r.trang_thai !== "da_duyet" } }); taiLai(); })}>
                {r.trang_thai === "da_duyet" ? "Bỏ duyệt" : "Duyệt"}
              </button>
            </div></td>
          </tr>)}
        </Bang>
      ) : (
        <TrangTrong tieuDe="Chưa có bài review nào" moTa={loc === "nhap" ? "Hiện không có bài review nào đang ở trạng thái Nháp."
          : loc === "da_duyet" ? "Chưa có bài review nào được duyệt đăng công khai." : "Các bài review nháp của nhà sách sẽ xuất hiện tại đây để biên tập và phê duyệt."}>
          {loc && <Link to={`${base}/review`} className="nut nut--phu nut--cach-tren">Xem tất cả review</Link>}
        </TrangTrong>
      )}
    </>}</DuLieu>
  );
}

function OReview({ bai, loiTruong }) {
  return <>
    <Truong nhan="Tiêu đề bài review" name="tieu_de" required maxLength={200} defaultValue={bai?.tieu_de} placeholder="Nhập tiêu đề bài review..." loi={loiTruong.tieu_de} />
    <Truong nhan="Tác giả bài review" name="tac_gia_review" required maxLength={120} defaultValue={bai?.tac_gia_review || "Nhà Sách Tri Thức"} placeholder="Nhà Sách Tri Thức" loi={loiTruong.tac_gia_review} />
    <Truong nhan="Nội dung bài viết" name="noi_dung" nhieuDong rows={14} required maxLength={20000} defaultValue={bai?.noi_dung} className="o-van-ban o-van-ban--lon"
      placeholder="Viết bài giới thiệu, cảm nhận và giá trị nổi bật của cuốn sách..." loi={loiTruong.noi_dung}
      goiY="Mẹo trình bày: để trống một dòng giữa các đoạn văn để trang chi tiết tự ngắt đoạn thoáng mắt." />
  </>;
}

function ReviewMoi() {
  const { luu, baoLoi, loiTruong, dangLuu } = useLuu();
  const nav = useNavigate();
  return <DuLieu duongDan="review">{(ds) => <>
    <DauTrang tieuDe="Viết bài review mới" duongDan={[`${base}/review`, "Review nhà sách", "Viết bài mới"]}>
      <Link to={`${base}/review`} className="nut nut--phu">← Danh sách review</Link>
    </DauTrang>
    {ds.sach_chua_co_review.length ? (
      <div className="bo-cuc-sua-sach">
        <form className="hop-trang" onSubmit={(e) => {
          e.preventDefault();
          const body = Object.fromEntries(new FormData(e.currentTarget));
          body.ma_sach = Number(body.ma_sach);
          luu(async () => { const bai = await api.quanLy("review", { method: "POST", body }); nav(`${base}/review/${bai.ma}/sua`); });
        }}>
          <h2 className="hop-trang__tieu-de">Nội dung bài review</h2>
          <div className="truong">
            <label className="truong__nhan" htmlFor="rv-sach">Sách được review <span className="truong__bat-buoc">*</span></label>
            <select id="rv-sach" name="ma_sach" className={`o-chon${loiTruong.ma_sach ? " o-chon--loi" : ""}`} defaultValue="" required>
              <option value="">— Chọn sách chưa có review —</option>
              {ds.sach_chua_co_review.map((s) => <option key={s.ma} value={s.ma}>{s.tieu_de} — {s.tac_gia}</option>)}
            </select>
            {loiTruong.ma_sach && <p className="truong__loi" role="alert">{loiTruong.ma_sach}</p>}
          </div>
          <OReview loiTruong={loiTruong} />
          {baoLoi}
          <div className="ql-review-hanh-dong">
            <button type="submit" className="nut nut--chinh nut--lon" disabled={dangLuu}>Lưu nháp</button>
            <Link to={`${base}/review`} className="nut nut--phu nut--lon">Hủy</Link>
          </div>
        </form>
        <aside className="ql-review-cot-phu">
          <section className="hop-trang">
            <h2 className="hop-trang__tieu-de">Quy trình đăng bài</h2>
            <div className="ql-review-trang-thai"><span className="nhan nhan--canh-bao">Nháp</span></div>
            <div className="bang-ngan-hang">
              <div className="bang-ngan-hang__dong"><span className="bang-ngan-hang__nhan">Bước 1</span><span className="bang-ngan-hang__gia-tri">Lưu nháp bài viết</span></div>
              <div className="bang-ngan-hang__dong"><span className="bang-ngan-hang__nhan">Bước 2</span><span className="bang-ngan-hang__gia-tri">Rà soát và chỉnh sửa</span></div>
              <div className="bang-ngan-hang__dong"><span className="bang-ngan-hang__nhan">Bước 3</span><span className="bang-ngan-hang__gia-tri">Duyệt để đăng công khai</span></div>
            </div>
          </section>
        </aside>
      </div>
    ) : (
      <TrangTrong tieuDe="Tất cả sách đã có review" moTa="Mỗi cuốn sách chỉ có một bài review. Hãy sửa bài đã có trong danh sách review.">
        <Link to={`${base}/review`} className="nut nut--phu nut--cach-tren">Xem danh sách review</Link>
      </TrangTrong>
    )}
  </>}</DuLieu>;
}

function SuaReview() {
  const { ma } = useParams();
  const { luu, baoLoi, loiTruong, dangLuu } = useLuu();
  return <DuLieu duongDan={`review/${ma}`}>{(bai, taiLai) => {
    const daDuyet = bai.trang_thai === "da_duyet";
    const doiDuyet = (duyet) => luu(async () => { await api.quanLy(`review/${bai.ma}`, { method: "PATCH", body: { duyet } }); taiLai(); });
    return <>
      <DauTrang tieuDe={`Biên tập bài review #${bai.ma}`} duongDan={[`${base}/review`, "Review nhà sách", `Sửa bài #${bai.ma}`]}>
        <Link to={`${base}/review`} className="nut nut--phu">← Danh sách review</Link>
      </DauTrang>
      <div className="bo-cuc-sua-sach">
        <form key={`${bai.tieu_de}-${bai.trang_thai}`} className="hop-trang" onSubmit={(e) => {
          e.preventDefault();
          const body = Object.fromEntries(new FormData(e.currentTarget));
          luu(async () => { await api.quanLy(`review/${bai.ma}`, { method: "PUT", body }); taiLai(); });
        }}>
          <h2 className="hop-trang__tieu-de">Nội dung bài review</h2>
          {daDuyet && (
            <div className="thong-bao thong-bao--thong-tin tieu-de-co-khoang">
              <span>Bài này đang hiển thị công khai. Sau khi bấm <strong>Lưu nháp</strong>, bài sẽ chuyển về trạng thái <strong>Nháp</strong> để bạn duyệt đăng lại.</span>
            </div>
          )}
          <OReview bai={bai} loiTruong={loiTruong} />
          {baoLoi}
          <div className="ql-review-hanh-dong">
            <button type="submit" className="nut nut--chinh nut--lon" disabled={dangLuu}>Lưu nháp</button>
            <Link to={`${base}/review`} className="nut nut--phu nut--lon">Hủy</Link>
          </div>
        </form>
        <aside className="ql-review-cot-phu">
          <section className="hop-trang" aria-label="Trạng thái phê duyệt">
            <h2 className="hop-trang__tieu-de">Trạng thái đăng</h2>
            <div className="ql-review-trang-thai"><NhanReview tt={bai.trang_thai} /></div>
            <div className="bang-ngan-hang bang-ngan-hang--cach">
              <div className="bang-ngan-hang__dong"><span className="bang-ngan-hang__nhan">Mã bài</span><span className="bang-ngan-hang__gia-tri">#{bai.ma}</span></div>
              <div className="bang-ngan-hang__dong"><span className="bang-ngan-hang__nhan">Tạo lúc</span><span className="bang-ngan-hang__gia-tri">{ngay(bai.tao_luc)}</span></div>
              <div className="bang-ngan-hang__dong"><span className="bang-ngan-hang__nhan">Duyệt lúc</span><span className="bang-ngan-hang__gia-tri">{bai.duyet_luc ? ngay(bai.duyet_luc) : "Chưa duyệt"}</span></div>
            </div>
            {daDuyet ? (
              <button type="button" className="nut nut--phu nut--rong nut-huy-don" disabled={dangLuu} onClick={() => doiDuyet(false)}>Bỏ duyệt (chuyển về Nháp)</button>
            ) : <>
              <p className="phu-de-trang tieu-de-co-khoang">Sau khi lưu chỉnh sửa xong, bấm nút bên dưới để đăng công khai lên trang chi tiết sách.</p>
              <button type="button" className="nut nut--vien-nhan nut--rong" disabled={dangLuu} onClick={() => doiDuyet(true)}>Duyệt và đăng công khai</button>
            </>}
          </section>
          <section className="hop-trang" aria-label="Sách được review">
            <h2 className="hop-trang__tieu-de">Sách liên kết</h2>
            <div className="tieu-de-co-khoang">
              <OSach sach={sachCuaReview(bai)} link={`/sach/${bai.ma_sach}`} phu={`${bai.sach?.tac_gia ? `${bai.sach.tac_gia} • ` : ""}Mã sách #${bai.ma_sach}`} />
            </div>
            <Link to={`/sach/${bai.ma_sach}`} className="nut nut--phu nut--nho nut--rong">Xem trang chi tiết sách →</Link>
          </section>
        </aside>
      </div>
    </>;
  }}</DuLieu>;
}

// ---------------- Tự động xử lý ----------------

function TuDong({ ds, taiLai }) {
  const { luu, baoLoi, loiTruong, dangLuu } = useLuu();
  const [soDon, setSoDon] = useState(null);
  const dangBat = ds.cai_dat.bat;
  const NhanTT = ({ tt }) => <span className={`nhan nhan--${NHAN_TT[tt]?.[1] || "trung-tinh"}`}>{NHAN_TT[tt]?.[0] || tt}</span>;
  return <>
    <DauTrang tieuDe="Tự động xử lý đơn hàng" moTa="Tự hoàn thành đơn đang giao quá thời gian cài đặt; tự hủy đơn chuyển khoản quá hạn chưa thanh toán (hoàn kho & lượt mã); đặt thời hạn khách tự hủy đơn trả khi nhận hàng.">
      <Link to={`${base}/don`} className="nut nut--phu nut--nho">Xem danh sách đơn</Link>
    </DauTrang>
    <section className="hop-trang hop-trang--cach-duoi" aria-labelledby="tieu-de-cau-hinh-tu-dong">
      <div className="dau-muc dau-muc--gon">
        <h2 id="tieu-de-cau-hinh-tu-dong" className="hop-trang__tieu-de">Cài đặt thời gian chuyển bước</h2>
        {dangBat ? <span className="nhan nhan--tot">Đang bật</span> : <span className="nhan nhan--trung-tinh">Đang tắt</span>}
      </div>
      <p className="dong-lan-chay">Lần chạy gần nhất: <strong>{ds.lan_chay_cuoi ? ngay(ds.lan_chay_cuoi) : "Chưa chạy lần nào"}</strong></p>
      <form onSubmit={(e) => {
        e.preventDefault();
        const body = Object.fromEntries(new FormData(e.currentTarget));
        body.bat = body.bat === "1";
        luu(async () => { const kq = await api.quanLy("tu-dong", { method: "PUT", body }); setSoDon(kq.so_don_den_han ?? 0); taiLai(); });
      }}>
        <div className="truong">
          <label className="cong-tac-tu-dong" htmlFor="td-bat">
            <input id="td-bat" type="checkbox" name="bat" value="1" defaultChecked={dangBat} />
            <span>
              <strong>Bật tự động xử lý đơn hàng</strong>
              <span className="cong-tac-tu-dong__mo-ta">Khi tắt, hệ thống giữ nguyên trạng thái đơn để quản lý cập nhật thủ công.</span>
            </span>
          </label>
        </div>
        <div className="luoi-form-3">
          {[["phut_giao", "Đang giao → Hoàn thành (phút)", "Đơn trả khi nhận hàng tự đánh dấu đã thanh toán khi hoàn thành (1–10.080 phút)."],
            ["phut_huy_chuyen_khoan", "Hủy chuyển khoản chưa trả sau (phút)", "Quá hạn sẽ tự hủy, trả lại tồn kho và lượt mã giảm giá (1–10.080 phút)."],
            ["phut_khach_huy", "Khách được tự hủy đơn trả khi nhận hàng trong (phút)", "Sau thời gian này nút hủy sẽ ẩn và đơn chỉ tự hoàn thành sau mốc này (1–10.080 phút)."],
          ].map(([name, nhan, goiY]) => (
            <Truong key={name} {...{ name, nhan, goiY }} type="number" min="1" max="10080" required defaultValue={ds.cai_dat[name]} loi={loiTruong[name]} />
          ))}
        </div>
        {baoLoi}
        {soDon !== null && <p className="thong-bao thong-bao--tot" role="status">Đã lưu cài đặt.{soDon > 0 && ` Có ${soDon} đơn đến hạn sẽ được xử lý ở lần chạy tới.`}</p>}
        <button type="submit" className="nut nut--chinh" disabled={dangLuu}>{dangLuu ? "Đang lưu…" : "Lưu cài đặt"}</button>
      </form>
    </section>
    <section aria-labelledby="tieu-de-nhat-ky-tu-dong">
      <div className="dau-muc dau-muc--gon">
        <h2 id="tieu-de-nhat-ky-tu-dong" className="hop-trang__tieu-de">Các lần tự chuyển gần đây</h2>
        <span className="nhan nhan--trung-tinh">{ds.ket_qua_gan_day.length} bản ghi</span>
      </div>
      {ds.ket_qua_gan_day.length ? (
        <Bang cot={["Mã đơn", "Chuyển trạng thái", "Lúc"]}>
          {ds.ket_qua_gan_day.map((m, i) => <tr key={`${m.ma_tra_cuu}-${i}`}>
            <td className="khong-xuong-dong chu-ma chu-dam">{m.ma_tra_cuu}</td>
            <td><div className="chuyen-buoc-td"><NhanTT tt={m.tu} /><span className="chuyen-buoc-td__mui-ten" aria-hidden="true">→</span><NhanTT tt={m.den} /></div></td>
            <td className="khong-xuong-dong chu-phu">{ngay(m.luc)}</td>
          </tr>)}
        </Bang>
      ) : <TrangTrong tieuDe="Chưa có đơn hàng nào được tự động chuyển bước" moTa="Khi hệ thống tự chuyển trạng thái đơn, 10 bản ghi gần nhất sẽ hiện tại đây." />}
    </section>
  </>;
}

export { SachQuanLy, SuaSach, Review, ReviewMoi, SuaReview };

const CAC_TRANG = {
  "danh-muc": DanhMuc, "ma-giam-gia": MaGiamGia, "danh-gia": DanhGia,
  "tu-dong": TuDong, "tong-quan": TongQuan, "khach-hang": KhachHang,
};

export function TrangQuanLy({ muc }) {
  const Trang = CAC_TRANG[muc];
  return <DuLieu duongDan={muc}>{(ds, taiLai) => <Trang ds={ds} taiLai={taiLai} />}</DuLieu>;
}
