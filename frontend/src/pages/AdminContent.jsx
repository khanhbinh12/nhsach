import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { api, maNgauNhien, ngay, taiCsvQuanLy, tien } from "../api";
import { TrangThaiTai } from "../components/Layout";
import { NhanDon, Truong } from "../components/Storefront";
import useTai from "../useTai";
import { TongTien } from "./Cart";

const base = "/quan-ly";

function Bang({ cot, children }) {
  return (
    <div className="hop-trang hop-bang"><div className="bang-cuon">
      <table className="bang-ql">
        <thead><tr>{cot.map((c) => <th key={c}>{c}</th>)}</tr></thead>
        <tbody>{children}</tbody>
      </table>
    </div></div>
  );
}

function useLuu() {
  const [loi, setLoi] = useState(null);
  const [loiTruong, setLoiTruong] = useState({});
  const [dangLuu, setDangLuu] = useState(false);
  async function luu(ham) {
    if (dangLuu) return;
    setDangLuu(true);
    setLoi(null);
    setLoiTruong({});
    try { await ham(); }
    catch (e) { setLoi(e.message); setLoiTruong(e.loiTruong || {}); }
    finally { setDangLuu(false); }
  }
  return { luu, loiTruong, dangLuu, baoLoi: loi && <p className="thong-bao thong-bao--loi" role="alert">{loi}</p> };
}

function DuLieu({ duongDan, children }) {
  const { duLieu, dangTai, loi, taiLai } = useTai(() => api.quanLy(duongDan), [duongDan]);
  return <TrangThaiTai dangTai={dangTai} loi={loi}>{duLieu && children(duLieu, taiLai)}</TrangThaiTai>;
}

function SachQuanLy() {
  const [loc, setLoc] = useState({ q: "", loc: "", danh_muc: "", trang: 1 });
  const kq = useTai(() => api.quanLy(`sach?${new URLSearchParams(loc)}`), [JSON.stringify(loc)]);
  const { luu, baoLoi } = useLuu();
  return (
    <>
      <div className="ql-dau-trang"><h1 className="tieu-de-trang">Quản lý sách</h1><Link className="nut nut--chinh" to={`${base}/sach/moi`}>Thêm sách</Link></div>
      <form className="ql-thanh-loc" onSubmit={(e) => {
        e.preventDefault();
        setLoc({ ...Object.fromEntries(new FormData(e.currentTarget)), trang: 1 });
      }}>
        <input aria-label="Tìm sách" name="q" className="o-nhap" placeholder="Tên sách hoặc tác giả" defaultValue={loc.q} />
        <select aria-label="Danh mục" name="danh_muc" className="o-chon" defaultValue={loc.danh_muc}>
          <option value="">Tất cả danh mục</option>
          {kq.duLieu?.danh_muc.map((d) => <option key={d.ma} value={d.duong_dan}>{d.ten}</option>)}
        </select>
        <select aria-label="Lọc sách" name="loc" className="o-chon" defaultValue={loc.loc}>
          <option value="">Tất cả sách</option><option value="sap_het">Sắp hết</option><option value="ngung_ban">Ngừng bán</option>
        </select>
        <button className="nut nut--phu">Lọc</button>
      </form>
      {baoLoi}
      <TrangThaiTai dangTai={kq.dangTai && !kq.duLieu} loi={kq.loi}>
        {kq.duLieu && (
          <>
            <Bang cot={["Tên sách", "Giá bán", "Tồn kho", "Trạng thái", "Thao tác"]}>
              {kq.duLieu.muc.map((s) => <tr key={s.ma}>
                <td><strong>{s.tieu_de}</strong><br /><small>{s.tac_gia}</small></td><td>{tien(s.gia)}</td>
                <td>{s.ton_kho}</td><td>{s.dang_ban ? "Đang bán" : "Ngừng bán"}</td>
                <td><div className="cum-thao-tac-bang">
                  <Link className="nut nut--phu nut--nho" to={`${base}/sach/${s.ma}/sua`}>Sửa</Link>
                  <button type="button" className="nut nut--nhe nut--nho" onClick={() => luu(async () => {
                    await api.quanLy(`sach/${s.ma}/ban`, { method: "PATCH", body: { dang_ban: !s.dang_ban } }); kq.taiLai();
                  })}>{s.dang_ban ? "Ngừng bán" : "Mở bán"}</button>
                </div></td>
              </tr>)}
            </Bang>
            {kq.duLieu.so_trang > 1 && <nav className="phan-trang" aria-label="Phân trang sách">
              <button className="phan-trang__nut" disabled={loc.trang <= 1} onClick={() => setLoc({ ...loc, trang: loc.trang - 1 })}>‹ Trước</button>
              <span>{loc.trang}/{kq.duLieu.so_trang}</span>
              <button className="phan-trang__nut" disabled={loc.trang >= kq.duLieu.so_trang} onClick={() => setLoc({ ...loc, trang: loc.trang + 1 })}>Sau ›</button>
            </nav>}
          </>
        )}
      </TrangThaiTai>
    </>
  );
}

const TRUONG_SACH = [
  ["tieu_de", "Tên sách", "text", true], ["tac_gia", "Tác giả", "text", true],
  ["nha_xuat_ban", "Nhà xuất bản"], ["nam_xuat_ban", "Năm xuất bản", "number"], ["so_trang", "Số trang", "number"],
  ["gia", "Giá bán", "number", true], ["gia_bia", "Giá bìa", "number", true], ["ton_kho", "Tồn kho", "number", true],
];

function FormSach({ sach, danhMuc }) {
  const { luu, loiTruong, baoLoi, dangLuu } = useLuu();
  const nav = useNavigate();
  const [maThaoTac] = useState(maNgauNhien);
  return (
    <>
      <div className="ql-dau-trang"><h1 className="tieu-de-trang">{sach ? "Sửa sách" : "Thêm sách"}</h1><Link className="nut nut--phu" to={`${base}/sach`}>Về danh sách</Link></div>
      <form className="hop-trang" onSubmit={(e) => {
        e.preventDefault();
        const form = new FormData(e.currentTarget);
        luu(async () => {
          await api.quanLy(sach ? `sach/${sach.ma}` : "sach", { method: sach ? "PUT" : "POST", body: form });
          nav(`${base}/sach`);
        });
      }}>
        <input type="hidden" name="ma_thao_tac" value={maThaoTac} />
        <input type="hidden" name="ton_kho_goc" value={sach?.ton_kho ?? 0} />
        <div className="luoi-form-2">
          {TRUONG_SACH.map(([name, nhan, type, required]) => <Truong key={name} {...{ name, nhan, type, required }} defaultValue={sach?.[name] ?? ""} loi={loiTruong[name]} />)}
          <label className="truong">Danh mục
            <select name="ma_danh_muc" className="o-chon" defaultValue={sach?.ma_danh_muc || ""} required>
              <option value="">Chọn danh mục</option>
              {danhMuc.map(({ danh_muc: d }) => <option key={d.ma} value={d.ma}>{d.ten}</option>)}
            </select>
          </label>
        </div>
        <Truong nhan="Mô tả" name="mo_ta" nhieuDong rows={4} defaultValue={sach?.mo_ta} />
        <div className="luoi-form-2">
          <Truong nhan="Ảnh bìa" type="file" accept="image/png,image/jpeg,image/webp" name="anh_bia" />
          <Truong nhan="Màu bìa" type="color" name="mau_bia" defaultValue={sach?.mau_bia || "#334455"} />
        </div>
        <label className="hop-kiem-ql"><input type="checkbox" name="dang_ban" value="1" defaultChecked={sach?.dang_ban ?? true} /> Đang bán</label>
        {baoLoi}
        <button className="nut nut--chinh" disabled={dangLuu}>Lưu sách</button>
      </form>
    </>
  );
}

function SuaSach() {
  const { ma } = useParams();
  return <DuLieu duongDan="danh-muc">{(ds) => ma
    ? <DuLieu duongDan={`sach/${ma}`}>{(sach) => <FormSach key={ma} sach={sach} danhMuc={ds} />}</DuLieu>
    : <FormSach danhMuc={ds} />}</DuLieu>;
}

function DanhMuc({ ds, taiLai }) {
  const [sua, setSua] = useState(null);
  const { luu, baoLoi, dangLuu } = useLuu();
  return (
    <>
      <h1 className="tieu-de-trang tieu-de-co-khoang">Danh mục sách</h1>
      <form key={sua?.ma || "moi"} className="hop-trang tieu-de-co-khoang" onSubmit={(e) => {
        e.preventDefault();
        const form = e.currentTarget;
        const body = Object.fromEntries(new FormData(form));
        luu(async () => {
          await api.quanLy(sua ? `danh-muc/${sua.ma}` : "danh-muc", { method: sua ? "PUT" : "POST", body });
          form.reset(); setSua(null); taiLai();
        });
      }}>
        <h2 className="hop-trang__tieu-de">{sua ? "Sửa danh mục" : "Thêm danh mục"}</h2>
        <div className="luoi-form-2">
          <Truong nhan="Tên danh mục" name="ten" required defaultValue={sua?.ten} />
          <Truong nhan="Đường dẫn không dấu" name="duong_dan" required defaultValue={sua?.duong_dan} />
          <Truong nhan="Thứ tự" name="thu_tu" type="number" min="0" defaultValue={sua?.thu_tu ?? 0} />
        </div>
        {baoLoi}
        <button className="nut nut--chinh" disabled={dangLuu}>Lưu danh mục</button>
        {sua && <button type="button" className="nut nut--nhe" onClick={() => setSua(null)}>Hủy sửa</button>}
      </form>
      <Bang cot={["Danh mục", "Đường dẫn", "Số sách", "Thao tác"]}>
        {ds.map(({ danh_muc: d, so_sach }) => <tr key={d.ma}><td>{d.ten}</td><td>{d.duong_dan}</td><td>{so_sach}</td><td>
          <div className="cum-thao-tac-bang">
            <button type="button" className="nut nut--phu nut--nho" onClick={() => { setSua(d); window.scrollTo(0, 0); }}>Sửa</button>
            <button type="button" className="nut nut--nhe nut--nho" disabled={so_sach > 0 || dangLuu} onClick={() => {
              if (window.confirm(`Xóa danh mục ${d.ten}?`)) luu(async () => { await api.quanLy(`danh-muc/${d.ma}`, { method: "DELETE" }); setSua(null); taiLai(); });
            }}>Xóa</button>
          </div>
        </td></tr>)}
      </Bang>
    </>
  );
}

function MaGiamGia({ ds, taiLai }) {
  const { luu, baoLoi, dangLuu } = useLuu();
  return (
    <>
      <h1 className="tieu-de-trang tieu-de-co-khoang">Mã giảm giá</h1>
      <form className="hop-trang tieu-de-co-khoang" onSubmit={(e) => {
        e.preventDefault();
        const form = e.currentTarget;
        const body = Object.fromEntries(new FormData(form));
        luu(async () => { await api.quanLy("ma-giam-gia", { method: "POST", body }); form.reset(); taiLai(); });
      }}>
        <h2 className="hop-trang__tieu-de">Tạo mã giảm giá</h2>
        <div className="luoi-form-2">
          <Truong nhan="Mã" name="ma" required />
          <label className="truong">Kiểu giảm<select className="o-chon" name="kieu"><option value="phan_tram">Phần trăm</option><option value="tien">Số tiền</option></select></label>
          <Truong nhan="Giá trị giảm" name="gia_tri" type="number" min="1" required />
          <Truong nhan="Đơn tối thiểu" name="don_toi_thieu" type="number" min="0" defaultValue="0" required />
          <Truong nhan="Hạn sử dụng" name="het_han" type="date" />
          <Truong nhan="Giới hạn lượt dùng" name="so_luot_toi_da" type="number" min="1" />
        </div>
        {baoLoi}<button className="nut nut--chinh" disabled={dangLuu}>Tạo mã</button>
      </form>
      <Bang cot={["Mã", "Mức giảm", "Lượt dùng", "Hạn sử dụng", "Thao tác"]}>
        {ds.map((m) => <tr key={m.ma}><td>{m.ma}</td><td>{m.kieu === "phan_tram" ? `${m.gia_tri}%` : tien(m.gia_tri)}</td>
          <td>{m.da_dung}{m.so_luot_toi_da && ` / ${m.so_luot_toi_da}`}</td><td>{m.het_han || "Không giới hạn"}</td>
          <td><button className="nut nut--phu nut--nho" disabled={dangLuu} onClick={() => luu(async () => {
            await api.quanLy(`ma-giam-gia/${encodeURIComponent(m.ma)}`, { method: "PATCH", body: {} }); taiLai();
          })}>{m.dang_bat ? "Tắt mã" : "Bật mã"}</button></td>
        </tr>)}
      </Bang>
    </>
  );
}

function DanhGia({ ds, taiLai }) {
  const { luu, baoLoi, dangLuu } = useLuu();
  return <>
    <h1 className="tieu-de-trang tieu-de-co-khoang">Đánh giá của khách</h1>{baoLoi}
    <Bang cot={["Sách", "Khách hàng", "Điểm", "Nội dung", "Thao tác"]}>
      {ds.map(({ danh_gia: d, sach, khach }) => <tr key={d.ma}>
        <td>{sach?.tieu_de}</td><td>{khach?.ho_ten}</td><td>{d.so_sao} ★</td><td>{d.noi_dung}</td>
        <td><button className="nut nut--phu nut--nho" disabled={dangLuu} onClick={() => luu(async () => {
          await api.quanLy(`danh-gia/${d.ma}`, { method: "PATCH", body: {} }); taiLai();
        })}>{d.an ? "Hiện đánh giá" : "Ẩn đánh giá"}</button></td>
      </tr>)}
    </Bang>
  </>;
}

function Review({ ds, taiLai }) {
  const [sua, setSua] = useState(null);
  const { luu, baoLoi, loiTruong, dangLuu } = useLuu();
  return <>
    <h1 className="tieu-de-trang tieu-de-co-khoang">Review của nhà sách</h1>
    <form key={sua?.ma || "moi"} className="hop-trang tieu-de-co-khoang" onSubmit={(e) => {
      e.preventDefault();
      const form = e.currentTarget;
      const body = Object.fromEntries(new FormData(form));
      if (!sua) body.ma_sach = Number(body.ma_sach);
      luu(async () => {
        await api.quanLy(sua ? `review/${sua.ma}` : "review", { method: sua ? "PUT" : "POST", body });
        form.reset(); setSua(null); taiLai();
      });
    }}>
      <h2 className="hop-trang__tieu-de">{sua ? "Sửa review" : "Tạo review nháp"}</h2>
      {!sua && <label className="truong">Sách<select className="o-chon" name="ma_sach" defaultValue="" required>
        <option value="">Chọn sách</option>
        {ds.sach_chua_co_review.map((s) => <option key={s.ma} value={s.ma}>{s.tieu_de}</option>)}
      </select></label>}
      <Truong nhan="Tiêu đề" name="tieu_de" required defaultValue={sua?.tieu_de} loi={loiTruong.tieu_de} />
      <Truong nhan="Bút danh" name="tac_gia_review" defaultValue={sua?.tac_gia_review || "Nhà Sách Tri Thức"} loi={loiTruong.tac_gia_review} />
      <Truong nhan="Nội dung" name="noi_dung" nhieuDong rows={6} required defaultValue={sua?.noi_dung} loi={loiTruong.noi_dung} />
      {baoLoi}<button className="nut nut--chinh" disabled={dangLuu}>Lưu review</button>
      {sua && <button type="button" className="nut nut--nhe" onClick={() => setSua(null)}>Hủy sửa</button>}
    </form>
    <Bang cot={["Bài review", "Sách", "Trạng thái", "Thao tác"]}>
      {ds.bai_review.map((r) => <tr key={r.ma}><td>{r.tieu_de}</td><td>{r.sach?.tieu_de}</td>
        <td>{r.trang_thai === "da_duyet" ? "Đã duyệt" : "Nháp"}</td>
        <td><div className="cum-thao-tac-bang">
          <button className="nut nut--phu nut--nho" onClick={() => { setSua(r); window.scrollTo(0, 0); }}>Sửa</button>
          <button className="nut nut--nhe nut--nho" disabled={dangLuu} onClick={() => luu(async () => {
            await api.quanLy(`review/${r.ma}`, { method: "PATCH", body: { duyet: r.trang_thai !== "da_duyet" } }); taiLai();
          })}>{r.trang_thai === "da_duyet" ? "Bỏ duyệt" : "Duyệt"}</button>
        </div></td>
      </tr>)}
    </Bang>
  </>;
}

function TuDong({ ds }) {
  const { luu, baoLoi, loiTruong, dangLuu } = useLuu();
  const [soDon, setSoDon] = useState(null);
  return <>
    <h1 className="tieu-de-trang tieu-de-co-khoang">Tự động xử lý đơn</h1>
    <form className="hop-trang" onSubmit={(e) => {
      e.preventDefault();
      const body = Object.fromEntries(new FormData(e.currentTarget));
      body.bat = body.bat === "1";
      luu(async () => {
        const daLuu = await api.quanLy("tu-dong", { method: "PUT", body });
        setSoDon(daLuu.so_don_den_han ?? 0);
      });
    }}>
      <label className="hop-kiem-ql"><input type="checkbox" name="bat" value="1" defaultChecked={ds.cai_dat.bat} /> Bật tự động xử lý</label>
      <div className="luoi-form-2">
        {[["phut_giao", "Tự chuyển sang đang giao sau (phút)"], ["phut_huy_chuyen_khoan", "Hủy chuyển khoản quá hạn sau (phút)"],
          ["phut_khach_huy", "Thời hạn khách được hủy (phút)"]].map(([name, nhan]) => (
          <Truong key={name} {...{ name, nhan }} type="number" min="1" max="10080" required defaultValue={ds.cai_dat[name]} loi={loiTruong[name]} />
        ))}
      </div>
      {baoLoi}<button className="nut nut--chinh" disabled={dangLuu}>Lưu cài đặt</button>
      {soDon !== null && <p className="thong-bao thong-bao--tot" role="status">
        Đã lưu cài đặt.{soDon > 0 && ` Có ${soDon} đơn sẽ được xử lý ở lần chạy tới.`}
      </p>}
    </form>
    <h2 className="hop-trang__tieu-de">Lịch sử xử lý</h2>
    {ds.lan_chay_cuoi && <p>Lần chạy gần nhất: {ngay(ds.lan_chay_cuoi)}</p>}
    {ds.ket_qua_gan_day?.length > 0 && <Bang cot={["Mã đơn", "Hành động", "Thời gian"]}>
      {ds.ket_qua_gan_day.map((d, i) => <tr key={`${d.ma_tra_cuu}-${i}`}><td>{d.ma_tra_cuu}</td><td>{d.tu} → {d.den}</td><td>{ngay(d.luc)}</td></tr>)}
    </Bang>}
  </>;
}

function TongQuan({ ds }) {
  const { luu, baoLoi, dangLuu } = useLuu();
  return <>
    <div className="ql-dau-trang"><h1 className="tieu-de-trang">Tổng quan</h1>
      <button className="nut nut--phu" disabled={dangLuu} onClick={() => luu(() => taiCsvQuanLy("doanh-thu.csv"))}>Xuất doanh thu CSV</button>
    </div>
    {baoLoi}
    <div className="luoi-form-2 tieu-de-co-khoang">
      {[["Doanh thu tháng", tien(ds.the.doanh_thu_thang)], ["Đơn chờ thanh toán", ds.don_cho_thanh_toan],
        ["Sách sắp hết", ds.the.sach_sap_het], ["Khách hàng", ds.the.so_khach]].map(([n, v]) =>
        <section className="hop-trang" key={n}><h2 className="hop-trang__tieu-de">{n}</h2><strong>{v}</strong></section>)}
    </div>
    <div className="luoi-form-2">
      <section><h2 className="hop-trang__tieu-de">Doanh thu theo tháng</h2><Bang cot={["Tháng", "Doanh thu"]}>
        {ds.doanh_thu_thang.map((d) => <tr key={d.thang}><td>{d.thang}</td><td>{tien(d.tien)}</td></tr>)}
      </Bang></section>
      <section><h2 className="hop-trang__tieu-de">Sách bán chạy</h2><Bang cot={["Sách", "Đã bán"]}>
        {ds.ban_chay.map(({ sach, so_ban }) => <tr key={sach.ma}><td>{sach.tieu_de}</td><td>{so_ban}</td></tr>)}
      </Bang></section>
      <section><h2 className="hop-trang__tieu-de">Doanh thu 30 ngày</h2><Bang cot={["Ngày", "Doanh thu"]}>
        {ds.doanh_thu_ngay.map((d) => <tr key={d.ngay}><td>{d.ngay}</td><td>{tien(d.tien)}</td></tr>)}
      </Bang></section>
      <section><h2 className="hop-trang__tieu-de">Sách sắp hết</h2><Bang cot={["Sách", "Tồn kho"]}>
        {ds.sap_het.map((d) => <tr key={d.ma}><td><Link to={`${base}/sach/${d.ma}/sua`}>{d.tieu_de}</Link></td><td>{d.ton_kho}</td></tr>)}
      </Bang></section>
    </div>
  </>;
}

function KhachHang({ ds }) {
  return <><h1 className="tieu-de-trang tieu-de-co-khoang">Khách hàng</h1><Bang cot={["Họ tên", "Email", "Điện thoại", "Đơn hàng", "Tổng chi"]}>
    {ds.map(({ khach: k, so_don, tong_chi }) => <tr key={k.ma}><td>{k.ho_ten}</td><td>{k.email}</td><td>{k.dien_thoai}</td><td>{so_don}</td><td>{tien(tong_chi)}</td></tr>)}
  </Bang></>;
}

function ChiTietDon({ don, hoaDon }) {
  return <>
    <div className="ql-dau-trang"><h1 className="tieu-de-trang">{hoaDon ? "Hóa đơn" : "Chi tiết đơn"} #{don.ma_tra_cuu}</h1>
      {hoaDon ? <button className="nut nut--chinh" onClick={() => window.print()}>In hóa đơn</button>
        : <Link className="nut nut--phu" to={`${base}/don/${don.ma}/hoa-don`}>Hóa đơn</Link>}
    </div>
    <section className="hop-trang tieu-de-co-khoang">
      {hoaDon && don.cua_hang && <div className="tieu-de-co-khoang">
        <h2 className="hop-trang__tieu-de">{don.cua_hang.ten}</h2>
        <p>{don.cua_hang.dia_chi} • {don.cua_hang.dien_thoai}</p>
      </div>}
      <h2 className="hop-trang__tieu-de">{don.ho_ten}</h2><p>{don.dien_thoai} • {don.dia_chi}</p>
      {don.ghi_chu && <p>{don.ghi_chu}</p>}<p>{ngay(don.tao_luc)} • {don.nhan_phuong_thuc}</p><NhanDon don={don} thanhToan />
    </section>
    <Bang cot={["Sách", "Đơn giá", "Số lượng", "Thành tiền"]}>
      {don.muc.map((m) => <tr key={m.ma_sach}><td>{m.tieu_de}</td><td>{tien(m.don_gia)}</td><td>{m.so_luong}</td><td>{tien(m.thanh_tien)}</td></tr>)}
    </Bang>
    <TongTien xem={don} />
  </>;
}

function DonQuanLy({ hoaDon }) {
  const { ma } = useParams();
  return <DuLieu duongDan={`don/${ma}`}>{(don) => <ChiTietDon don={don} hoaDon={hoaDon} />}</DuLieu>;
}

export { SachQuanLy, SuaSach, DonQuanLy };

const CAC_TRANG = {
  "danh-muc": DanhMuc, "ma-giam-gia": MaGiamGia, "danh-gia": DanhGia,
  review: Review, "tu-dong": TuDong, "tong-quan": TongQuan, "khach-hang": KhachHang,
};

export function TrangQuanLy({ muc }) {
  const Trang = CAC_TRANG[muc];
  return <DuLieu duongDan={muc}>{(ds, taiLai) => <Trang ds={ds} taiLai={taiLai} />}</DuLieu>;
}
