// Gọi REST API của Flask; tự gắn JWT vào header Authorization.
const KHOA_TOKEN = "nha_sach_token";
const KHOA_TOKEN_QL = "nha_sach_token_quan_ly";

export class LoiApi extends Error {
  constructor(thongBao, maTrang, loiTruong = {}) {
    super(thongBao);
    this.maTrang = maTrang;
    this.loiTruong = loiTruong;
  }
}

export const token = {
  khach: () => localStorage.getItem(KHOA_TOKEN),
  quanLy: () => localStorage.getItem(KHOA_TOKEN_QL),
  luuKhach: (t) => (t ? localStorage.setItem(KHOA_TOKEN, t) : localStorage.removeItem(KHOA_TOKEN)),
  luuQuanLy: (t) => (t ? localStorage.setItem(KHOA_TOKEN_QL, t) : localStorage.removeItem(KHOA_TOKEN_QL)),
};

async function goi(duongDan, { method = "GET", body, quanLy = false, signal } = {}) {
  const headers = { Accept: "application/json" };
  // /auth/* không cần token; 401 ở đó là sai mật khẩu, không phải token hết hạn.
  const t = duongDan.startsWith("/auth/") ? null : quanLy ? token.quanLy() : token.khach();
  if (t) headers.Authorization = `Bearer ${t}`;
  const form = body instanceof FormData;
  if (body !== undefined && !form) headers["Content-Type"] = "application/json";
  const tra = await fetch(`/api${duongDan}`, {
    method,
    headers,
    signal,
    body: form || body === undefined ? body : JSON.stringify(body),
  });
  const duLieu = await tra.json().catch(() => ({}));
  if (!tra.ok) {
    if (tra.status === 401 && t) {
      // Token hết hạn: xóa, báo cho giao diện, rồi gọi lại không kèm token.
      // Trang công khai vẫn tải được; trang cần đăng nhập sẽ nhận 401 lần nữa.
      (quanLy ? token.luuQuanLy : token.luuKhach)(null);
      window.dispatchEvent(new Event(quanLy ? "quan-ly-het-phien" : "khach-het-phien"));
      return goi(duongDan, { method, body, quanLy, signal });
    }
    throw new LoiApi(duLieu.loi || `Lỗi ${tra.status}`, tra.status, duLieu.loi_truong || {});
  }
  return duLieu;
}

const thamSo = (obj) => {
  const q = new URLSearchParams();
  Object.entries(obj).forEach(([k, v]) => v !== undefined && v !== null && v !== "" && q.set(k, v));
  const s = q.toString();
  return s ? `?${s}` : "";
};

export const api = {
  trangChu: (vuaXem) => goi(`/trang-chu${thamSo({ vua_xem: vuaXem.join(",") })}`),
  danhMuc: () => goi("/danh-muc"),
  goiY: (q, signal) => goi(`/goi-y${thamSo({ q })}`, { signal }),
  timSach: (boLoc) => goi(`/sach${thamSo(boLoc)}`),
  chiTietSach: (ma, vuaXem) => goi(`/sach/${ma}${thamSo({ vua_xem: vuaXem.join(",") })}`),
  danhGia: (ma, so_sao, noi_dung) => goi(`/sach/${ma}/danh-gia`, { method: "POST", body: { so_sao, noi_dung } }),

  dangNhap: (email, mat_khau) => goi("/auth/dang-nhap", { method: "POST", body: { email, mat_khau } }),
  dangKy: (duLieu) => goi("/auth/dang-ky", { method: "POST", body: duLieu }),
  toi: () => goi("/toi"),
  suaHoSo: (duLieu) => goi("/toi", { method: "PUT", body: duLieu }),

  tinhGio: (gio, ma_giam_gia) => goi("/gio/tinh", { method: "POST", body: { gio, ma_giam_gia } }),
  datHang: (duLieu) => goi("/don", { method: "POST", body: duLieu }),
  datHangVangLai: (duLieu) => goi("/don-vang-lai", { method: "POST", body: duLieu }),
  donVangLai: (khoa) => goi(`/don-vang-lai/${encodeURIComponent(khoa)}`),
  huyDonVangLai: (khoa) => goi(`/don-vang-lai/${encodeURIComponent(khoa)}/huy`, { method: "POST", body: {} }),
  donCuaToi: (loc) => goi(`/don${thamSo({ loc })}`),
  chiTietDon: (ma) => goi(`/don/${encodeURIComponent(ma)}`),
  huyDon: (ma) => goi(`/don/${encodeURIComponent(ma)}/huy`, { method: "POST", body: {} }),

  dangNhapQuanLy: (mat_khau) => goi("/auth/quan-ly", { method: "POST", body: { mat_khau } }),
  donQuanLy: (boLoc) => goi(`/quan-ly/don${thamSo(boLoc)}`, { quanLy: true }),
  doiTrangThai: (ma, trang_thai, da_hoan_tien = false) =>
    goi(`/quan-ly/don/${ma}/trang-thai`, { method: "POST", body: { trang_thai, da_hoan_tien }, quanLy: true }),
  xacNhanThanhToan: (ma) => goi(`/quan-ly/don/${ma}/da-thanh-toan`, { method: "POST", body: {}, quanLy: true }),
  quanLy: (duongDan, tuyChon) => goi(`/quan-ly/${duongDan}`, { ...tuyChon, quanLy: true }),
};

export async function taiCsvQuanLy(ten) {
  const tra = await fetch(`/api/quan-ly/xuat/${ten}`, { headers: { Authorization: `Bearer ${token.quanLy()}` } });
  if (!tra.ok) throw new Error("Không thể tải báo cáo.");
  const url = URL.createObjectURL(await tra.blob());
  const link = document.createElement("a");
  link.href = url;
  link.download = ten;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

// Mã chống gửi trùng đơn. crypto.randomUUID chỉ có trên HTTPS/localhost; mở qua IP mạng LAN
// (demo trên điện thoại) thì dùng getRandomValues, hàm này có ở mọi ngữ cảnh.
export const maNgauNhien = () => crypto.randomUUID?.()
  ?? Array.from(crypto.getRandomValues(new Uint8Array(16)), (b) => b.toString(16).padStart(2, "0")).join("");

export const tien =(so) => `${(so ?? 0).toLocaleString("vi-VN")} đ`;
export const ngay = (iso) => (iso ? new Date(iso).toLocaleString("vi-VN") : "");
