// Trạng thái dùng chung: khách đang đăng nhập và giỏ hàng (giỏ lưu ở localStorage).
import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from "react";
import { api, token } from "./api";

const NguCanh = createContext(null);
const KHOA_GIO = "nha_sach_gio";
const KHOA_VUA_XEM = "nha_sach_vua_xem";

const docJson = (khoa, macDinh) => {
  try {
    return JSON.parse(localStorage.getItem(khoa)) ?? macDinh;
  } catch {
    return macDinh;
  }
};

// localStorage do người dùng sửa được: chỉ giữ dòng giỏ hợp lệ để không làm sập trang.
const docGio = () => {
  const gio = docJson(KHOA_GIO, []);
  return Array.isArray(gio)
    ? gio.filter((m) => Number.isInteger(m?.ma) && Number.isInteger(m?.so_luong) && m.so_luong > 0)
    : [];
};

export function KhoUngDung({ children }) {
  const [khach, setKhach] = useState(null);
  // Có token thì phải hỏi /api/toi xong mới biết đã đăng nhập hay chưa.
  const [sanSang, setSanSang] = useState(() => !token.khach());
  const [gio, setGio] = useState(docGio);
  const [maGiamGia, setMaGiamGia] = useState("");
  const [soDonXuLy, setSoDonXuLy] = useState(0);
  const [toast, setToast] = useState(null);
  const gioHienTai = useRef(gio);
  gioHienTai.current = gio;

  // Hỏi lại /api/toi: biết còn đăng nhập không và số đơn đang xử lý (chấm đỏ trên menu tài khoản).
  const taiLaiKhach = useCallback(() => {
    if (!token.khach()) return Promise.resolve();
    return api.toi()
      .then((d) => { setKhach(d.khach); setSoDonXuLy(d.so_don_dang_xu_ly || 0); })
      .catch(() => setKhach(null));
  }, []);
  useEffect(() => { taiLaiKhach().finally(() => setSanSang(true)); }, [taiLaiKhach]);
  useEffect(() => localStorage.setItem(KHOA_GIO, JSON.stringify(gio)), [gio]);
  useEffect(() => {
    const hetPhien = () => setKhach(null);
    window.addEventListener("khach-het-phien", hetPhien);
    return () => window.removeEventListener("khach-het-phien", hetPhien);
  }, []);

  const dangNhap = useCallback((duLieu) => {
    token.luuKhach(duLieu.token);
    setKhach(duLieu.khach);
    taiLaiKhach();
  }, [taiLaiKhach]);
  const dangXuat = useCallback(() => {
    token.luuKhach(null);
    setKhach(null);
    setSoDonXuLy(0);
  }, []);

  const datSoLuong = useCallback((ma, soLuong) => {
    // Giữ nguyên vị trí dòng trong giỏ; số lượng 0 thì bỏ dòng.
    setGio((cu) => (soLuong > 0
      ? cu.map((m) => (m.ma === ma ? { ...m, so_luong: soLuong } : m))
      : cu.filter((m) => m.ma !== ma)));
  }, []);
  const thongBao = useCallback((loai, chu, coNutDat = false) => setToast({ loai, chu, coNutDat, id: Date.now() }), []);
  // Thêm sách vào giỏ, chặn vượt tồn kho như server cũ; imLang=true khi "Mua ngay" (chuyển trang luôn, không cần toast).
  const themVaoGio = useCallback((sach, soLuong = 1, { imLang = false } = {}) => {
    const daCo = gioHienTai.current.find((m) => m.ma === sach.ma)?.so_luong || 0;
    if (sach.ton_kho <= 0) {
      thongBao("loi", `«${sach.tieu_de}» đã tạm hết hàng.`);
      return false;
    }
    if (daCo + soLuong > sach.ton_kho) {
      thongBao("loi", `«${sach.tieu_de}» chỉ còn ${sach.ton_kho} cuốn${daCo ? `, giỏ của bạn đã có ${daCo}` : ""}.`);
      return false;
    }
    setGio((cu) => (daCo
      ? cu.map((m) => (m.ma === sach.ma ? { ...m, so_luong: m.so_luong + soLuong } : m))
      : [...cu, { ma: sach.ma, so_luong: soLuong }]));
    if (!imLang) thongBao("tot", `Đã thêm «${sach.tieu_de}» vào giỏ hàng.`, true);
    return true;
  }, [thongBao]);
  // Bỏ khỏi giỏ những sách server không còn bán (ngừng bán / đã xóa), nếu không khách bị kẹt ở bước đặt hàng.
  const giuSachConBan = useCallback((cacMa) => {
    const con = new Set(cacMa);
    setGio((cu) => (cu.every((m) => con.has(m.ma)) ? cu : cu.filter((m) => con.has(m.ma))));
  }, []);
  const xoaGio = useCallback(() => {
    setGio([]);
    setMaGiamGia("");
  }, []);

  const giaTri = useMemo(
    () => ({
      khach, sanSang, setKhach, dangNhap, dangXuat, soDonXuLy, taiLaiKhach,
      gio, themVaoGio, datSoLuong, xoaGio, giuSachConBan, maGiamGia, setMaGiamGia,
      soTrongGio: gio.reduce((t, m) => t + m.so_luong, 0),
      toast, thongBao, dongToast: () => setToast(null),
    }),
    [khach, sanSang, dangNhap, dangXuat, soDonXuLy, taiLaiKhach, gio, themVaoGio, datSoLuong, xoaGio, giuSachConBan, maGiamGia, toast, thongBao],
  );
  return <NguCanh.Provider value={giaTri}>{children}</NguCanh.Provider>;
}

export const useKho = () => useContext(NguCanh);

export const vuaXem = {
  lay: () => docJson(KHOA_VUA_XEM, []),
  ghi: (ma) => localStorage.setItem(KHOA_VUA_XEM, JSON.stringify([ma, ...vuaXem.lay().filter((x) => x !== ma)].slice(0, 8))),
};
