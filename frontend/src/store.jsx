// Trạng thái dùng chung: khách đang đăng nhập và giỏ hàng (giỏ lưu ở localStorage).
import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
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

  useEffect(() => {
    if (token.khach()) api.toi().then((d) => setKhach(d.khach)).catch(() => setKhach(null)).finally(() => setSanSang(true));
  }, []);
  useEffect(() => localStorage.setItem(KHOA_GIO, JSON.stringify(gio)), [gio]);
  useEffect(() => {
    const hetPhien = () => setKhach(null);
    window.addEventListener("khach-het-phien", hetPhien);
    return () => window.removeEventListener("khach-het-phien", hetPhien);
  }, []);

  const dangNhap = useCallback((duLieu) => {
    token.luuKhach(duLieu.token);
    setKhach(duLieu.khach);
  }, []);
  const dangXuat = useCallback(() => {
    token.luuKhach(null);
    setKhach(null);
  }, []);

  const datSoLuong = useCallback((ma, soLuong) => {
    // Giữ nguyên vị trí dòng trong giỏ; số lượng 0 thì bỏ dòng.
    setGio((cu) => (soLuong > 0
      ? cu.map((m) => (m.ma === ma ? { ...m, so_luong: soLuong } : m))
      : cu.filter((m) => m.ma !== ma)));
  }, []);
  const themVaoGio = useCallback((ma, soLuong = 1) => {
    setGio((cu) => {
      const co = cu.find((m) => m.ma === ma);
      return co
        ? cu.map((m) => (m.ma === ma ? { ...m, so_luong: m.so_luong + soLuong } : m))
        : [...cu, { ma, so_luong: soLuong }];
    });
  }, []);
  const xoaGio = useCallback(() => {
    setGio([]);
    setMaGiamGia("");
  }, []);

  const giaTri = useMemo(
    () => ({
      khach, sanSang, setKhach, dangNhap, dangXuat,
      gio, themVaoGio, datSoLuong, xoaGio, maGiamGia, setMaGiamGia,
      soTrongGio: gio.reduce((t, m) => t + m.so_luong, 0),
    }),
    [khach, sanSang, dangNhap, dangXuat, gio, themVaoGio, datSoLuong, xoaGio, maGiamGia],
  );
  return <NguCanh.Provider value={giaTri}>{children}</NguCanh.Provider>;
}

export const useKho = () => useContext(NguCanh);

export const vuaXem = {
  lay: () => docJson(KHOA_VUA_XEM, []),
  ghi: (ma) => localStorage.setItem(KHOA_VUA_XEM, JSON.stringify([ma, ...vuaXem.lay().filter((x) => x !== ma)].slice(0, 8))),
};
